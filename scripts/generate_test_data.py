"""
Test data generator for development and testing
"""
import random
import uuid
from datetime import datetime, timedelta
from app.database import SessionLocal, init_db
from app.models import Alert, CorrelationRule


def generate_test_alerts(count=50):
    """Generate test alerts"""
    print(f"Generating {count} test alerts...")
    
    db = SessionLocal()
    
    severities = ["low", "medium", "high", "critical"]
    sources = ["wazuh", "elasticsearch", "firewall", "ids"]
    statuses = ["open", "investigating", "closed"]
    
    titles = [
        "Suspicious Network Activity Detected",
        "Multiple Failed Login Attempts",
        "Malware Detected on Endpoint",
        "Unusual Outbound Traffic",
        "Brute Force Attack Detected",
        "Potential Data Exfiltration",
        "Privilege Escalation Attempt",
        "Port Scan Detected",
        "SQL Injection Attempt",
        "Web Application Attack"
    ]
    
    try:
        for i in range(count):
            alert = Alert(
                alert_id=f"test-alert-{uuid.uuid4()}",
                source=random.choice(sources),
                severity=random.choice(severities),
                title=random.choice(titles),
                description=f"Test alert generated for development - #{i+1}",
                raw_data={
                    "source_ip": f"192.168.{random.randint(1,254)}.{random.randint(1,254)}",
                    "destination_ip": f"10.0.{random.randint(1,254)}.{random.randint(1,254)}",
                    "timestamp": (datetime.utcnow() - timedelta(hours=random.randint(0, 72))).isoformat()
                },
                status=random.choice(statuses),
                ml_score=random.uniform(0.5, 0.95)
            )
            
            db.add(alert)
        
        db.commit()
        print(f"✓ Generated {count} test alerts")
    
    except Exception as e:
        print(f"Error generating alerts: {str(e)}")
        db.rollback()
    
    finally:
        db.close()


def generate_correlation_rules():
    """Generate sample correlation rules"""
    print("Generating correlation rules...")
    
    db = SessionLocal()
    
    rules = [
        {
            "rule_id": "rule_brute_force",
            "name": "Multiple Failed Logins",
            "description": "Detect brute force attacks based on failed login attempts",
            "conditions": {
                "event_type": "failed_login"
            },
            "time_window": 300,
            "threshold": 5,
            "severity": "high"
        },
        {
            "rule_id": "rule_port_scan",
            "name": "Port Scan Detection",
            "description": "Detect port scanning activity",
            "conditions": {
                "event_type": "connection_attempt"
            },
            "time_window": 60,
            "threshold": 10,
            "severity": "medium"
        },
        {
            "rule_id": "rule_data_exfil",
            "name": "Data Exfiltration Pattern",
            "description": "Detect potential data exfiltration",
            "conditions": {
                "event_type": "outbound_connection",
                "data_size": {"op": "gt", "value": 1000000}
            },
            "time_window": 600,
            "threshold": 3,
            "severity": "critical"
        }
    ]
    
    try:
        for rule_data in rules:
            # Check if exists
            existing = db.query(CorrelationRule).filter(
                CorrelationRule.rule_id == rule_data["rule_id"]
            ).first()
            
            if not existing:
                rule = CorrelationRule(**rule_data, is_active=True)
                db.add(rule)
        
        db.commit()
        print(f"✓ Generated {len(rules)} correlation rules")
    
    except Exception as e:
        print(f"Error generating rules: {str(e)}")
        db.rollback()
    
    finally:
        db.close()


def main():
    """Main function"""
    print("\n" + "="*50)
    print("SOC Automation - Test Data Generator")
    print("="*50 + "\n")
    
    # Initialize database
    print("Initializing database...")
    init_db()
    print("✓ Database initialized\n")
    
    # Generate data
    generate_test_alerts(50)
    generate_correlation_rules()
    
    print("\n" + "="*50)
    print("Test data generation completed!")
    print("="*50 + "\n")


if __name__ == "__main__":
    main()
