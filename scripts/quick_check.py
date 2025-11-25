#!/usr/bin/env python3
"""Quick System Check - Database counts and API status"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Alert, ThreatIntel, User
from app.config import settings

print("=" * 70)
print("🔍 SOC PLATFORM QUICK CHECK")
print("=" * 70)
print()

# Check database
print("📊 DATABASE STATUS")
print("-" * 70)
db = SessionLocal()

try:
    user_count = db.query(User).count()
    alert_count = db.query(Alert).count()
    threat_count = db.query(ThreatIntel).count()
    
    print(f"✅ Users: {user_count}")
    print(f"{'✅' if alert_count > 0 else '⚠️ '} Alerts: {alert_count}")
    print(f"{'✅' if threat_count > 0 else '⚠️ '} Threat Intel IOCs: {threat_count}")
    
    if alert_count > 0:
        latest = db.query(Alert).order_by(Alert.created_at.desc()).first()
        print(f"\n📌 Latest Alert:")
        print(f"   Title: {latest.title}")
        print(f"   Severity: {latest.severity}")
        print(f"   Status: {latest.status}")
    else:
        print("\n⚠️  No alerts in database! Run:")
        print("   python scripts/generate_realistic_data.py --count 100 --hours 24")
    
    if threat_count > 0:
        print(f"\n🛡️  Threat Intelligence Sources:")
        sources = db.execute("SELECT DISTINCT source, COUNT(*) FROM threat_intel GROUP BY source").fetchall()
        for source, count in sources:
            print(f"   - {source}: {count} IOCs")
    else:
        print("\n⚠️  No threat intelligence! Run:")
        print("   python scripts/import_threat_intel.py")
    
except Exception as e:
    print(f"❌ Database error: {str(e)}")
finally:
    db.close()

print()
print("🔐 API KEYS CONFIGURATION")
print("-" * 70)

keys_status = {
    "OTX": settings.OTX_API_KEY != "your-otx-api-key" and settings.OTX_API_KEY,
    "VirusTotal": settings.VIRUSTOTAL_API_KEY != "your-virustotal-api-key" and settings.VIRUSTOTAL_API_KEY,
    "AbuseIPDB": settings.ABUSEIPDB_API_KEY != "your-abuseipdb-api-key" and settings.ABUSEIPDB_API_KEY,
}

for name, configured in keys_status.items():
    status = "✅ Configured" if configured else "❌ Not configured"
    print(f"{name}: {status}")

if not all(keys_status.values()):
    print("\n⚠️  Missing API keys! Add them to .env file")
    print("   See GET_API_KEYS.md for instructions")

print()
print("=" * 70)
print("🎯 SUMMARY")
print("=" * 70)

issues = []
if alert_count == 0:
    issues.append("No alerts - need to generate sample data")
if threat_count == 0:
    issues.append("No threat intel - need to import IOCs")
if not all(keys_status.values()):
    issues.append("Missing API keys - limited threat intelligence")

if not issues:
    print("✅ Everything looks good! Your SOC platform is ready!")
    print(f"\n📊 Platform Stats:")
    print(f"   - {alert_count} security alerts")
    print(f"   - {threat_count} threat indicators")
    print(f"   - {user_count} users")
    print(f"\n🌐 Access your platform:")
    print(f"   Frontend: http://localhost:3000")
    print(f"   API: http://localhost:8000/api/docs")
else:
    print("⚠️  Issues found:")
    for i, issue in enumerate(issues, 1):
        print(f"   {i}. {issue}")
    print("\n💡 Quick fixes:")
    if alert_count == 0:
        print("   docker exec soc-automation-api python scripts/generate_realistic_data.py --count 100 --hours 24")
    if threat_count == 0:
        print("   docker exec soc-automation-api python scripts/import_threat_intel.py")

print("=" * 70)
