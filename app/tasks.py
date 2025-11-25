from celery import Celery
from celery.schedules import crontab
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)

# Create Celery app
celery_app = Celery(
    "soc_automation",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
)

# Periodic tasks schedule
celery_app.conf.beat_schedule = {
    "fetch-siem-alerts": {
        "task": "app.tasks.fetch_siem_alerts",
        "schedule": 60.0,  # Every minute
    },
    "retrain-ml-models": {
        "task": "app.tasks.retrain_ml_models",
        "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    "cleanup-old-data": {
        "task": "app.tasks.cleanup_old_data",
        "schedule": crontab(hour=3, minute=0),  # Daily at 3 AM
    },
}


@celery_app.task(name="app.tasks.fetch_siem_alerts")
def fetch_siem_alerts():
    """Fetch and process SIEM alerts"""
    logger.info("Fetching SIEM alerts")
    
    try:
        import asyncio
        from app.integrations.elasticsearch import elasticsearch_client
        from app.integrations.wazuh import wazuh_client
        from app.services.threat_intel import threat_intel_service
        from app.ml.models import anomaly_detector, alert_classifier
        from app.services.correlation import correlation_engine
        from app.database import SessionLocal
        from app.models import Alert
        import uuid
        
        db = SessionLocal()
        
        # Fetch alerts from Elasticsearch
        loop = asyncio.get_event_loop()
        es_alerts = loop.run_until_complete(
            elasticsearch_client.search_alerts(time_range=1, size=50)
        )
        
        for alert_data in es_alerts:
            try:
                # Check if alert already exists
                existing = db.query(Alert).filter(
                    Alert.alert_id == alert_data.get("_id")
                ).first()
                
                if existing:
                    continue
                
                # Enrich with threat intelligence
                enriched = loop.run_until_complete(
                    threat_intel_service.enrich_alert(alert_data)
                )
                
                # ML analysis
                is_anomaly, anomaly_score = anomaly_detector.predict(alert_data)
                classification, confidence = alert_classifier.predict(alert_data)
                
                # Create alert record
                alert = Alert(
                    alert_id=alert_data.get("_id", str(uuid.uuid4())),
                    source="elasticsearch",
                    severity=alert_data.get("severity", "medium"),
                    title=alert_data.get("title", "Unknown"),
                    description=alert_data.get("description", ""),
                    raw_data=alert_data,
                    enriched_data=enriched.get("enrichments", []),
                    ml_score=anomaly_score,
                    ml_classification=classification,
                    status="open"
                )
                
                db.add(alert)
                db.commit()
                
                # Correlate events
                loop.run_until_complete(
                    correlation_engine.correlate_events(alert_data)
                )
                
                logger.info(f"Processed alert: {alert.alert_id}")
            
            except Exception as e:
                logger.error(f"Error processing alert: {str(e)}")
                continue
        
        db.close()
        logger.info(f"Processed {len(es_alerts)} SIEM alerts")
        
    except Exception as e:
        logger.error(f"Error in fetch_siem_alerts task: {str(e)}")


@celery_app.task(name="app.tasks.retrain_ml_models")
def retrain_ml_models():
    """Retrain ML models with recent data"""
    logger.info("Retraining ML models")
    
    try:
        from app.database import SessionLocal
        from app.models import Alert
        from app.ml.models import anomaly_detector, alert_classifier
        
        db = SessionLocal()
        
        # Fetch recent alerts for training
        alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(1000).all()
        
        if len(alerts) < 100:
            logger.warning("Insufficient data for retraining")
            db.close()
            return
        
        # Prepare training data
        training_data = [alert.raw_data for alert in alerts if alert.raw_data]
        
        # Retrain anomaly detector
        anomaly_detector.train(training_data)
        
        # Retrain classifier if we have labels
        labels = [alert.ml_classification for alert in alerts if alert.ml_classification]
        if len(labels) >= 20:
            alert_classifier.train(training_data[:len(labels)], labels)
        
        db.close()
        logger.info("ML models retrained successfully")
    
    except Exception as e:
        logger.error(f"Error in retrain_ml_models task: {str(e)}")


@celery_app.task(name="app.tasks.cleanup_old_data")
def cleanup_old_data():
    """Clean up old data from database"""
    logger.info("Cleaning up old data")
    
    try:
        from datetime import timedelta
        from app.database import SessionLocal
        from app.models import Alert, PlaybookExecution
        from sqlalchemy import func
        
        db = SessionLocal()
        
        # Delete alerts older than 90 days with status 'closed'
        cutoff_date = func.now() - timedelta(days=90)
        deleted_alerts = db.query(Alert).filter(
            Alert.status == "closed",
            Alert.created_at < cutoff_date
        ).delete()
        
        # Delete old playbook executions
        deleted_executions = db.query(PlaybookExecution).filter(
            PlaybookExecution.started_at < cutoff_date
        ).delete()
        
        db.commit()
        db.close()
        
        logger.info(
            f"Cleaned up {deleted_alerts} alerts and "
            f"{deleted_executions} playbook executions"
        )
    
    except Exception as e:
        logger.error(f"Error in cleanup_old_data task: {str(e)}")


@celery_app.task(name="app.tasks.execute_playbook_async")
def execute_playbook_async(playbook_name: str, context: dict):
    """Execute a playbook asynchronously"""
    logger.info(f"Executing playbook asynchronously: {playbook_name}")
    
    try:
        import asyncio
        from app.services.playbook import playbook_engine
        
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(
            playbook_engine.execute_playbook(playbook_name, context)
        )
        
        return result
    
    except Exception as e:
        logger.error(f"Error executing playbook: {str(e)}")
        return {"status": "failed", "error": str(e)}
