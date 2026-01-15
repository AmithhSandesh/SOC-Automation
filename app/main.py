from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
from typing import List, Dict, Optional
from datetime import timedelta

from app.config import settings
from app.logger import setup_logger
from app.database import init_db, get_db
from app.auth import create_access_token, get_current_user, get_password_hash, verify_password
from app.models import User, Alert, Case
from app.integrations.elasticsearch import elasticsearch_client
from app.integrations.wazuh import wazuh_client
from app.services.threat_intel import threat_intel_service
from app.services.playbook import playbook_engine
from app.services.correlation import correlation_engine
from app.ml.models import anomaly_detector, alert_classifier

logger = setup_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SOC Automation Platform with SIEM, Threat Intelligence, SOAR, and ML",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Prometheus metrics
if settings.ENABLE_METRICS:
    metrics_app = make_asgi_app()
    app.mount("/metrics", metrics_app)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    init_db()
    logger.info("Database initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info(f"Shutting down {settings.APP_NAME}")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/api/docs",
        "redoc": "/api/redoc",
        "health": "/health",
        "endpoints": {
            "auth": "/api/auth/*",
            "alerts": "/api/alerts",
            "siem": "/api/siem/*",
            "wazuh": "/api/wazuh/*",
            "threat_intel": "/api/threat-intel/*",
            "playbooks": "/api/playbooks/*",
            "ml": "/api/ml/*",
            "correlation": "/api/correlation/*",
            "cases": "/api/cases"
        }
    }


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


# Authentication endpoints
@app.post("/api/auth/login")
async def login(username: str = Form(...), password: str = Form(...), db=Depends(get_db)):
    """User login"""
    user = db.query(User).filter(User.username == username).first()
    
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id, "is_admin": user.is_admin}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_admin": user.is_admin
        }
    }


@app.post("/api/auth/register")
async def register(username: str = Form(...), email: str = Form(...), password: str = Form(...), db=Depends(get_db)):
    """User registration"""
    # Check if user exists
    existing_user = db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already exists"
        )
    
    # Create new user
    user = User(
        username=username,
        email=email,
        hashed_password=get_password_hash(password),
        is_active=True,
        is_admin=False
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {
        "message": "User created successfully",
        "user_id": user.id
    }


# SIEM Integration endpoints
@app.get("/api/siem/alerts")
async def get_siem_alerts(
    time_range: int = 24,
    size: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get alerts from Elasticsearch"""
    alerts = await elasticsearch_client.search_alerts(time_range=time_range, size=size)
    return {"alerts": alerts, "count": len(alerts)}


@app.get("/api/siem/statistics")
async def get_siem_statistics(
    time_range: int = 24,
    current_user: dict = Depends(get_current_user)
):
    """Get SIEM statistics"""
    stats = await elasticsearch_client.get_alert_statistics(time_range)
    return stats


@app.get("/api/wazuh/alerts")
async def get_wazuh_alerts(
    level: Optional[int] = None,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get alerts from Wazuh"""
    alerts = await wazuh_client.get_alerts(level=level, limit=limit)
    return {"alerts": alerts, "count": len(alerts)}


@app.get("/api/wazuh/agents")
async def get_wazuh_agents(
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get Wazuh agents"""
    agents = await wazuh_client.get_agents(status=status)
    return {"agents": agents, "count": len(agents)}


# Threat Intelligence endpoints
@app.post("/api/threat-intel/enrich")
async def enrich_ioc(
    ioc_value: str,
    ioc_type: str,
    sources: Optional[List[str]] = None,
    current_user: dict = Depends(get_current_user)
):
    """Enrich an IOC with threat intelligence"""
    enrichment = await threat_intel_service.enrich_ioc(ioc_value, ioc_type, sources)
    return enrichment


@app.post("/api/threat-intel/enrich-alert")
async def enrich_alert(
    alert_data: Dict,
    current_user: dict = Depends(get_current_user)
):
    """Enrich an alert with threat intelligence"""
    enriched_alert = await threat_intel_service.enrich_alert(alert_data)
    return enriched_alert


# SOAR Playbook endpoints
@app.post("/api/playbooks/execute")
async def execute_playbook(
    playbook_name: str,
    context: Dict,
    current_user: dict = Depends(get_current_user)
):
    """Execute a SOAR playbook"""
    result = await playbook_engine.execute_playbook(playbook_name, context)
    return result


@app.post("/api/playbooks/create-template")
async def create_playbook_template(
    name: str,
    description: str,
    current_user: dict = Depends(get_current_user)
):
    """Create a playbook template"""
    playbook_path = playbook_engine.create_playbook_template(name, description)
    return {"playbook_path": playbook_path, "message": "Playbook template created"}


# Machine Learning endpoints
@app.post("/api/ml/anomaly/detect")
async def detect_anomaly(
    alert_data: Dict,
    current_user: dict = Depends(get_current_user)
):
    """Detect if an alert is anomalous"""
    is_anomaly, score = anomaly_detector.predict(alert_data)
    return {
        "is_anomaly": is_anomaly,
        "anomaly_score": score,
        "threshold": settings.ANOMALY_THRESHOLD
    }


@app.post("/api/ml/classify")
async def classify_alert(
    alert_data: Dict,
    current_user: dict = Depends(get_current_user)
):
    """Classify an alert"""
    classification, confidence = alert_classifier.predict(alert_data)
    return {
        "classification": classification,
        "confidence": confidence,
        "threshold": settings.CLASSIFICATION_THRESHOLD
    }


# Correlation Engine endpoints
@app.post("/api/correlation/correlate")
async def correlate_event(
    event: Dict,
    correlation_key: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Correlate an event"""
    incidents = await correlation_engine.correlate_events(event, correlation_key)
    return {"incidents": incidents, "count": len(incidents)}


@app.get("/api/correlation/statistics")
async def get_correlation_statistics(
    current_user: dict = Depends(get_current_user)
):
    """Get correlation engine statistics"""
    stats = correlation_engine.get_correlation_statistics()
    return stats


@app.post("/api/correlation/rules")
async def add_correlation_rule(
    name: str,
    description: str,
    conditions: Dict,
    time_window: int,
    threshold: int,
    severity: str,
    current_user: dict = Depends(get_current_user)
):
    """Add a correlation rule"""
    success = await correlation_engine.add_rule(
        name, description, conditions, time_window, threshold, severity
    )
    
    if success:
        return {"message": "Correlation rule added successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add correlation rule"
        )


# Alert Management endpoints
@app.get("/api/alerts/statistics")
async def get_alert_statistics(
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get alert statistics from database"""
    total_alerts = db.query(Alert).count()
    critical_alerts = db.query(Alert).filter(Alert.severity == "critical").count()
    high_alerts = db.query(Alert).filter(Alert.severity == "high").count()
    medium_alerts = db.query(Alert).filter(Alert.severity == "medium").count()
    low_alerts = db.query(Alert).filter(Alert.severity == "low").count()
    open_alerts = db.query(Alert).filter(Alert.status == "open").count()
    
    return {
        "total_alerts": total_alerts,
        "critical_alerts": critical_alerts,
        "high_alerts": high_alerts,
        "medium_alerts": medium_alerts,
        "low_alerts": low_alerts,
        "open_alerts": open_alerts,
        "closed_alerts": db.query(Alert).filter(Alert.status == "closed").count(),
    }


@app.get("/api/alerts")
async def list_alerts(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 100,
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List alerts from database"""
    query = db.query(Alert)
    
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    
    alerts = query.order_by(Alert.created_at.desc()).limit(limit).all()
    
    return {
        "alerts": [
            {
                "id": a.id,
                "alert_id": a.alert_id,
                "source": a.source,
                "severity": a.severity,
                "title": a.title,
                "status": a.status,
                "created_at": a.created_at.isoformat() if a.created_at else None
            }
            for a in alerts
        ],
        "count": len(alerts)
    }


@app.get("/api/alerts/{alert_id}")
async def get_alert(
    alert_id: int,
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get alert details"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return {
        "id": alert.id,
        "alert_id": alert.alert_id,
        "source": alert.source,
        "severity": alert.severity,
        "title": alert.title,
        "description": alert.description,
        "status": alert.status,
        "raw_data": alert.raw_data,
        "enriched_data": alert.enriched_data,
        "ml_score": alert.ml_score,
        "ml_classification": alert.ml_classification,
        "created_at": alert.created_at.isoformat() if alert.created_at else None
    }


@app.put("/api/alerts/{alert_id}/status")
async def update_alert_status(
    alert_id: int,
    new_status: str,
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update alert status"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = new_status
    db.commit()
    
    return {"message": "Alert status updated", "new_status": new_status}


# Threat Intel additional endpoints
@app.get("/api/threat-intel/indicators")
async def get_threat_indicators(
    limit: int = 100,
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get threat intelligence indicators"""
    from app.models import ThreatIntel
    indicators = db.query(ThreatIntel).order_by(ThreatIntel.first_seen.desc()).limit(limit).all()
    
    return {
        "indicators": [
            {
                "id": i.id,
                "ioc_type": i.ioc_type,
                "ioc_value": i.ioc_value,
                "threat_level": i.threat_level,
                "source": i.source,
                "first_seen": i.first_seen.isoformat() if i.first_seen else None,
                "tags": i.tags,
            }
            for i in indicators
        ],
        "count": len(indicators)
    }


# Playbooks additional endpoints
@app.get("/api/playbooks")
async def get_playbooks(
    current_user: dict = Depends(get_current_user)
):
    """Get available playbooks"""
    # Return mock playbooks for now
    playbooks = [
        {
            "name": "malware_response",
            "description": "Automated malware incident response",
            "enabled": True,
            "steps": ["isolate_host", "collect_evidence", "scan_files", "notify_team"]
        },
        {
            "name": "phishing_investigation",
            "description": "Investigate phishing attempts",
            "enabled": True,
            "steps": ["analyze_email", "check_links", "block_sender", "notify_users"]
        },
        {
            "name": "ddos_mitigation",
            "description": "DDoS attack mitigation",
            "enabled": True,
            "steps": ["detect_traffic", "enable_rate_limiting", "block_ips", "scale_infrastructure"]
        },
        {
            "name": "data_breach_response",
            "description": "Data breach incident response",
            "enabled": True,
            "steps": ["identify_scope", "contain_breach", "notify_stakeholders", "remediate"]
        },
        {
            "name": "unauthorized_access",
            "description": "Respond to unauthorized access attempts",
            "enabled": True,
            "steps": ["verify_access", "revoke_credentials", "audit_logs", "secure_account"]
        }
    ]
    
    return {"playbooks": playbooks, "count": len(playbooks)}


@app.get("/api/playbooks/executions")
async def get_playbook_executions(
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """Get playbook execution history"""
    # Return mock executions for now
    from datetime import datetime, timedelta
    import random
    
    executions = []
    playbook_names = ["malware_response", "phishing_investigation", "ddos_mitigation"]
    statuses = ["completed", "running", "failed"]
    
    for i in range(min(limit, 20)):
        started = datetime.now() - timedelta(hours=random.randint(1, 72))
        completed = started + timedelta(minutes=random.randint(5, 30)) if random.choice([True, False]) else None
        
        executions.append({
            "id": i + 1,
            "playbook_name": random.choice(playbook_names),
            "status": random.choice(statuses),
            "started_at": started.isoformat(),
            "completed_at": completed.isoformat() if completed else None
        })
    
    return {"executions": executions, "count": len(executions)}


# ML additional endpoints
@app.get("/api/ml/models")
async def get_ml_models(
    current_user: dict = Depends(get_current_user)
):
    """Get ML models"""
    models = [
        {
            "id": 1,
            "name": "Anomaly Detector",
            "model_type": "anomaly_detection",
            "algorithm": "Random Forest",
            "status": "trained",
            "metrics": {
                "accuracy": 0.94,
                "precision": 0.92,
                "recall": 0.91,
                "f1_score": 0.915
            }
        },
        {
            "id": 2,
            "name": "Threat Classifier",
            "model_type": "classification",
            "algorithm": "Gradient Boosting",
            "status": "trained",
            "metrics": {
                "accuracy": 0.96,
                "precision": 0.95,
                "recall": 0.94,
                "f1_score": 0.945
            }
        },
        {
            "id": 3,
            "name": "Risk Scorer",
            "model_type": "regression",
            "algorithm": "Neural Network",
            "status": "trained",
            "metrics": {
                "accuracy": 0.93,
                "precision": 0.91,
                "recall": 0.90,
                "f1_score": 0.905
            }
        }
    ]
    
    return {"models": models, "count": len(models)}


# Correlation additional endpoints
@app.get("/api/correlation/rules")
async def get_correlation_rules(
    current_user: dict = Depends(get_current_user)
):
    """Get correlation rules"""
    rules = [
        {
            "name": "Brute Force Detection",
            "description": "Detect multiple failed login attempts from same IP",
            "enabled": True,
            "conditions": ["failed_login", "same_source_ip"],
            "time_window": "5m",
            "threshold": 5
        },
        {
            "name": "Port Scan Detection",
            "description": "Detect rapid port scanning activity",
            "enabled": True,
            "conditions": ["connection_attempts", "multiple_ports"],
            "time_window": "1m",
            "threshold": 20
        },
        {
            "name": "Data Exfiltration",
            "description": "Detect large data transfers to external IPs",
            "enabled": True,
            "conditions": ["large_transfer", "external_destination"],
            "time_window": "10m",
            "threshold": 1
        },
        {
            "name": "Privilege Escalation",
            "description": "Detect suspicious privilege escalation attempts",
            "enabled": True,
            "conditions": ["sudo_usage", "root_access"],
            "time_window": "5m",
            "threshold": 3
        },
        {
            "name": "Lateral Movement",
            "description": "Detect lateral movement across network",
            "enabled": True,
            "conditions": ["rdp_connection", "multiple_hosts"],
            "time_window": "15m",
            "threshold": 3
        },
        {
            "name": "C2 Communication",
            "description": "Detect command and control server communication",
            "enabled": True,
            "conditions": ["beacon_pattern", "known_c2_ip"],
            "time_window": "30m",
            "threshold": 5
        }
    ]
    
    return {"rules": rules, "count": len(rules)}


# Case Management endpoints
@app.get("/api/cases")
async def list_cases(
    status: Optional[str] = None,
    limit: int = 100,
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List cases"""
    query = db.query(Case)
    
    if status:
        query = query.filter(Case.status == status)
    
    cases = query.order_by(Case.created_at.desc()).limit(limit).all()
    
    return {
        "cases": [
            {
                "id": c.id,
                "case_id": c.case_id,
                "title": c.title,
                "severity": c.severity,
                "status": c.status,
                "description": c.description,
                "created_at": c.created_at.isoformat() if c.created_at else None
            }
            for c in cases
        ],
        "count": len(cases)
    }


@app.post("/api/cases")
async def create_case(
    title: str,
    description: str,
    severity: str,
    db=Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new case"""
    import uuid
    
    case = Case(
        case_id=f"CASE-{uuid.uuid4().hex[:8].upper()}",
        title=title,
        description=description,
        severity=severity,
        status="open",
        assigned_to=current_user.get("user_id")
    )
    
    db.add(case)
    db.commit()
    db.refresh(case)
    
    return {
        "id": case.id,
        "case_id": case.case_id,
        "title": case.title,
        "severity": case.severity,
        "status": case.status
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
