#!/usr/bin/env python3
"""Quick API Test Script"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import settings
import requests

print("🔍 TESTING API KEYS")
print("=" * 60)

# Test OTX
print("\n1️⃣ Testing AlienVault OTX...")
if settings.OTX_API_KEY and settings.OTX_API_KEY != "your-otx-api-key":
    try:
        response = requests.get(
            "https://otx.alienvault.com/api/v1/pulses/subscribed",
            headers={"X-OTX-API-KEY": settings.OTX_API_KEY},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            print(f"   ✅ OTX API WORKING! ({count} pulses available)")
        else:
            print(f"   ⚠️  OTX API returned status {response.status_code}")
    except Exception as e:
        print(f"   ❌ OTX Error: {str(e)}")
else:
    print("   ⚠️  OTX API key not configured")

# Test VirusTotal
print("\n2️⃣ Testing VirusTotal...")
if settings.VIRUSTOTAL_API_KEY and settings.VIRUSTOTAL_API_KEY != "your-virustotal-api-key":
    try:
        response = requests.get(
            "https://www.virustotal.com/api/v3/files/44d88612fea8a8f36de82e1278abb02f",
            headers={"x-apikey": settings.VIRUSTOTAL_API_KEY},
            timeout=10
        )
        if response.status_code == 200:
            print("   ✅ VirusTotal API WORKING!")
        elif response.status_code == 401:
            print("   ❌ VirusTotal: Invalid API key")
        else:
            print(f"   ⚠️  VirusTotal returned status {response.status_code}")
    except Exception as e:
        print(f"   ❌ VirusTotal Error: {str(e)}")
else:
    print("   ⚠️  VirusTotal API key not configured")

# Test AbuseIPDB
print("\n3️⃣ Testing AbuseIPDB...")
if settings.ABUSEIPDB_API_KEY and settings.ABUSEIPDB_API_KEY != "your-abuseipdb-api-key":
    try:
        response = requests.get(
            "https://api.abuseipdb.com/api/v2/check",
            headers={"Key": settings.ABUSEIPDB_API_KEY, "Accept": "application/json"},
            params={"ipAddress": "8.8.8.8", "maxAgeInDays": "90"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ AbuseIPDB API WORKING!")
        elif response.status_code == 401:
            print("   ❌ AbuseIPDB: Invalid API key")
        else:
            print(f"   ⚠️  AbuseIPDB returned status {response.status_code}")
    except Exception as e:
        print(f"   ❌ AbuseIPDB Error: {str(e)}")
else:
    print("   ⚠️  AbuseIPDB API key not configured")

# Test URLhaus (no key needed)
print("\n4️⃣ Testing URLhaus (public API)...")
try:
    response = requests.get("https://urlhaus-api.abuse.ch/v1/urls/recent/limit/1/", timeout=10)
    if response.status_code == 200:
        data = response.json()
        count = len(data.get('urls', []))
        print(f"   ✅ URLhaus API WORKING! ({count} URLs available)")
    else:
        print(f"   ⚠️  URLhaus returned status {response.status_code}")
except Exception as e:
    print(f"   ❌ URLhaus Error: {str(e)}")

# Test Feodo Tracker (no key needed)
print("\n5️⃣ Testing Feodo Tracker (public API)...")
try:
    response = requests.get("https://feodotracker.abuse.ch/downloads/ipblocklist_recommended.json", timeout=10)
    if response.status_code == 200:
        data = response.json()
        count = len(data)
        print(f"   ✅ Feodo Tracker API WORKING! ({count} C2 IPs available)")
    else:
        print(f"   ⚠️  Feodo Tracker returned status {response.status_code}")
except Exception as e:
    print(f"   ❌ Feodo Tracker Error: {str(e)}")

print("\n" + "=" * 60)
print("✅ API TEST COMPLETE!")
print("\nSummary:")
print("   - APIs with ✅ are working and ready to use")
print("   - APIs with ⚠️  need configuration or have limitations")
print("   - APIs with ❌ have errors that need to be fixed")
print("=" * 60)
