#!/usr/bin/env python3
"""
Realistic Security Event Generator
Generates realistic security events based on real-world attack patterns
"""

import asyncio
import random
import json
from datetime import datetime, timedelta
from typing import List, Dict
import ipaddress
import hashlib
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models import Alert
from app.database import SessionLocal
from app.auth import get_password_hash


# Real attack patterns and IOCs
ATTACK_PATTERNS = {
    "brute_force": {
        "sources": ["45.142.212.61", "185.220.101.34", "192.42.116.41", "198.98.57.207"],
        "targets": ["ssh", "rdp", "ftp", "web_admin"],
        "severity": "high",
        "description_templates": [
            "Multiple failed login attempts from {source} to {target}",
            "Brute force attack detected from {source} targeting {target} service",
            "Suspicious login pattern from {source} - {attempts} failed attempts"
        ]
    },
    "port_scan": {
        "sources": ["103.224.182.251", "185.220.101.47", "192.42.116.13"],
        "targets": ["tcp/22", "tcp/80", "tcp/443", "tcp/3389", "tcp/445"],
        "severity": "medium",
        "description_templates": [
            "Port scan detected from {source} - {ports_scanned} ports scanned",
            "Reconnaissance activity from {source} targeting ports {target}",
            "Network scan from {source} - potential attack preparation"
        ]
    },
    "malware": {
        "hashes": [
            "44d88612fea8a8f36de82e1278abb02f",  # Real malware hash (EICAR test)
            "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f",
            "3395856ce81f2b7382dee72602f798b642f14140",
        ],
        "families": ["Emotet", "TrickBot", "Qbot", "IcedID", "Dridex", "Zeus"],
        "severity": "critical",
        "description_templates": [
            "Malware detected: {family} variant (hash: {hash})",
            "Malicious file identified: {hash} - {family} family",
            "Endpoint infected with {family} malware"
        ]
    },
    "c2_communication": {
        "sources": ["172.16.10.45", "10.0.5.123", "192.168.1.157"],
        "c2_servers": ["185.220.102.8", "45.142.214.123", "103.224.182.240"],
        "severity": "critical",
        "description_templates": [
            "C2 communication detected from {source} to {c2_server}",
            "Outbound connection to known C2 server {c2_server}",
            "Potential botnet activity - {source} contacting {c2_server}"
        ]
    },
    "web_attack": {
        "attack_types": ["SQL Injection", "XSS", "Path Traversal", "RCE", "CSRF"],
        "sources": ["45.142.215.92", "185.220.101.71", "103.224.182.199"],
        "severity": "high",
        "description_templates": [
            "{attack_type} attempt detected from {source}",
            "Web application attack: {attack_type} from {source}",
            "Malicious web request from {source} - {attack_type}"
        ]
    },
    "privilege_escalation": {
        "techniques": [
            "Sudo exploit",
            "SUID binary abuse",
            "Kernel exploit",
            "DLL hijacking",
            "Token manipulation"
        ],
        "severity": "critical",
        "description_templates": [
            "Privilege escalation attempt detected: {technique}",
            "Suspicious elevation of privileges using {technique}",
            "Security violation: {technique} on system {target}"
        ]
    },
    "data_exfiltration": {
        "protocols": ["FTP", "HTTP", "DNS", "ICMP", "SMB"],
        "sources": ["192.168.10.55", "10.0.20.101", "172.16.5.88"],
        "severity": "critical",
        "description_templates": [
            "Large data transfer detected from {source} via {protocol}",
            "Potential data exfiltration: {size}GB transferred via {protocol}",
            "Suspicious outbound traffic from {source} - {size}GB in {duration}min"
        ]
    },
    "phishing": {
        "indicators": [
            "Suspicious email attachment: invoice.zip",
            "Credential harvesting page detected",
            "Malicious link clicked",
            "Office macro enabled",
            "Credential theft attempt"
        ],
        "severity": "high",
        "description_templates": [
            "Phishing attempt detected: {indicator}",
            "User clicked malicious link: {indicator}",
            "Email security alert: {indicator}"
        ]
    }
}

# Real threat actor groups
THREAT_ACTORS = [
    "APT28", "APT29", "Lazarus Group", "FIN7", "DarkSide",
    "REvil", "Conti", "LockBit", "ALPHV", "BlackCat"
]

# Real vulnerability CVEs
VULNERABILITIES = [
    "CVE-2021-44228",  # Log4Shell
    "CVE-2022-30190",  # Follina
    "CVE-2023-23397",  # Outlook
    "CVE-2023-3519",   # Citrix
    "CVE-2023-38831",  # WinRAR
]


def generate_alert_id() -> str:
    """Generate unique alert ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = ''.join(random.choices('0123456789ABCDEF', k=8))
    return f"AL-{timestamp}-{random_part}"


def generate_event(event_type: str, timestamp: datetime = None) -> Dict:
    """Generate a realistic security event"""
    if timestamp is None:
        timestamp = datetime.now()
    
    pattern = ATTACK_PATTERNS.get(event_type, ATTACK_PATTERNS["brute_force"])
    
    # Build event based on type
    event = {
        "alert_id": generate_alert_id(),
        "source": "siem",
        "severity": pattern["severity"],
        "timestamp": timestamp.isoformat(),
        "event_type": event_type,
        "raw_data": {}
    }
    
    # Type-specific fields
    if event_type == "brute_force":
        source = random.choice(pattern["sources"])
        target = random.choice(pattern["targets"])
        attempts = random.randint(10, 150)
        template = random.choice(pattern["description_templates"])
        
        event["title"] = f"Brute Force Attack from {source}"
        event["description"] = template.format(
            source=source,
            target=target,
            attempts=attempts
        )
        event["raw_data"] = {
            "source_ip": source,
            "target_service": target,
            "failed_attempts": attempts,
            "usernames_tried": ["admin", "root", "user", "administrator"][:attempts],
            "time_window": "5 minutes"
        }
    
    elif event_type == "port_scan":
        source = random.choice(pattern["sources"])
        ports_scanned = random.randint(20, 500)
        template = random.choice(pattern["description_templates"])
        
        event["title"] = f"Port Scan from {source}"
        event["description"] = template.format(
            source=source,
            ports_scanned=ports_scanned,
            target=random.choice(pattern["targets"])
        )
        event["raw_data"] = {
            "source_ip": source,
            "ports_scanned": ports_scanned,
            "scan_type": random.choice(["SYN", "TCP Connect", "UDP", "Xmas"]),
            "duration": f"{random.randint(1, 60)} seconds"
        }
    
    elif event_type == "malware":
        hash_val = random.choice(pattern["hashes"])
        family = random.choice(pattern["families"])
        template = random.choice(pattern["description_templates"])
        
        event["title"] = f"Malware Detected: {family}"
        event["description"] = template.format(
            family=family,
            hash=hash_val
        )
        event["raw_data"] = {
            "file_hash": hash_val,
            "malware_family": family,
            "file_path": f"/tmp/malicious_{random.randint(1000,9999)}.exe",
            "detection_method": random.choice(["signature", "heuristic", "behavioral"]),
            "threat_score": random.randint(80, 100)
        }
    
    elif event_type == "c2_communication":
        source = random.choice(pattern["sources"])
        c2_server = random.choice(pattern["c2_servers"])
        template = random.choice(pattern["description_templates"])
        
        event["title"] = "C2 Communication Detected"
        event["description"] = template.format(
            source=source,
            c2_server=c2_server
        )
        event["raw_data"] = {
            "source_ip": source,
            "destination_ip": c2_server,
            "protocol": random.choice(["HTTP", "HTTPS", "DNS", "IRC"]),
            "bytes_transferred": random.randint(1000, 50000),
            "threat_actor": random.choice(THREAT_ACTORS)
        }
    
    elif event_type == "web_attack":
        source = random.choice(pattern["sources"])
        attack_type = random.choice(pattern["attack_types"])
        template = random.choice(pattern["description_templates"])
        
        event["title"] = f"Web Attack: {attack_type}"
        event["description"] = template.format(
            attack_type=attack_type,
            source=source
        )
        event["raw_data"] = {
            "source_ip": source,
            "attack_type": attack_type,
            "target_url": f"/admin/login.php?id={random.randint(1,100)}",
            "payload": "' OR '1'='1",
            "blocked": random.choice([True, False])
        }
    
    elif event_type == "privilege_escalation":
        technique = random.choice(pattern["techniques"])
        template = random.choice(pattern["description_templates"])
        
        event["title"] = "Privilege Escalation Attempt"
        event["description"] = template.format(
            technique=technique,
            target=f"HOST-{random.randint(100,999)}"
        )
        event["raw_data"] = {
            "technique": technique,
            "user": f"user{random.randint(1,100)}",
            "target_privilege": "root",
            "cve": random.choice(VULNERABILITIES),
            "success": random.choice([True, False])
        }
    
    elif event_type == "data_exfiltration":
        source = random.choice(pattern["sources"])
        protocol = random.choice(pattern["protocols"])
        size = round(random.uniform(0.5, 50), 2)
        duration = random.randint(1, 120)
        template = random.choice(pattern["description_templates"])
        
        event["title"] = "Data Exfiltration Detected"
        event["description"] = template.format(
            source=source,
            protocol=protocol,
            size=size,
            duration=duration
        )
        event["raw_data"] = {
            "source_ip": source,
            "protocol": protocol,
            "data_size_gb": size,
            "duration_minutes": duration,
            "destination": f"external-{random.randint(1,100)}.com"
        }
    
    elif event_type == "phishing":
        indicator = random.choice(pattern["indicators"])
        template = random.choice(pattern["description_templates"])
        
        event["title"] = "Phishing Attempt"
        event["description"] = template.format(indicator=indicator)
        event["raw_data"] = {
            "indicator": indicator,
            "user_email": f"user{random.randint(1,100)}@company.com",
            "sender": f"attacker{random.randint(1,100)}@suspicious.com",
            "subject": "Urgent: Account Verification Required",
            "clicked": random.choice([True, False])
        }
    
    return event


async def generate_realistic_alerts(count: int = 100, hours: int = 24):
    """Generate realistic security alerts"""
    print(f"🚀 Generating {count} realistic security alerts over {hours} hours...")
    
    db = SessionLocal()
    generated = 0
    
    try:
        # Distribute events over time period
        start_time = datetime.now() - timedelta(hours=hours)
        time_increment = timedelta(hours=hours) / count
        
        for i in range(count):
            # Random event type with realistic distribution
            event_type = random.choices(
                list(ATTACK_PATTERNS.keys()),
                weights=[30, 20, 10, 15, 15, 5, 3, 2],  # Realistic distribution
                k=1
            )[0]
            
            # Generate timestamp
            event_time = start_time + (time_increment * i) + timedelta(
                minutes=random.randint(-30, 30)
            )
            
            # Generate event
            event_data = generate_event(event_type, event_time)
            
            # Create alert in database
            alert = Alert(
                alert_id=event_data["alert_id"],
                source=event_data["source"],
                severity=event_data["severity"],
                title=event_data["title"],
                description=event_data["description"],
                raw_data=event_data["raw_data"],
                status="open",
                created_at=event_time
            )
            
            db.add(alert)
            generated += 1
            
            if generated % 10 == 0:
                db.commit()
                print(f"   Generated {generated}/{count} alerts...")
        
        db.commit()
        print(f"✅ Successfully generated {generated} realistic security alerts!")
        print(f"\n📊 Event Distribution:")
        for event_type in ATTACK_PATTERNS.keys():
            print(f"   - {event_type}: ~{count // len(ATTACK_PATTERNS)} events")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate realistic security events")
    parser.add_argument("--count", type=int, default=100, help="Number of events to generate")
    parser.add_argument("--hours", type=int, default=24, help="Time range in hours")
    
    args = parser.parse_args()
    
    asyncio.run(generate_realistic_alerts(args.count, args.hours))
