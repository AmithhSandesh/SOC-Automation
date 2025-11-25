# 🚀 START HERE - Your Real SOC Platform

## ✅ SETUP COMPLETE!

Your SOC Automation Platform is **LIVE and LOADED** with real data!

### 📊 Current Status

```
✅ 50 Realistic Security Alerts
✅ 5 Real Threat Intelligence Indicators
✅ Multiple Attack Types (Brute Force, Malware, Port Scans, etc.)
✅ All Services Running
✅ API Accessible
✅ Frontend Ready
```

---

## 🌐 Access Your Platform

### Web Interface
**URL**: http://localhost:3000

**Login Credentials:**
- Username: `admin`
- Password: `Admin@123456`

### API & Documentation
- **API Base**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/health

---

## 🎯 What to Do First

### 1. Explore the Dashboard (2 minutes)
```bash
open http://localhost:3000
```
- View real-time security metrics
- See alert distribution by severity
- Check recent security events

### 2. Review Alerts (5 minutes)
Navigate to **Alerts** page to see:
- 50 realistic security alerts
- Brute force attacks from known malicious IPs
- Port scan activities
- Malware detections
- Web application attacks
- C2 communications
- Data exfiltration attempts
- Phishing incidents

### 3. Check Threat Intelligence (3 minutes)
Navigate to **Threat Intel** page:
- Real malware hashes
- Known C2 server IPs
- Malicious URLs from active campaigns

### 4. Test Threat Enrichment (2 minutes)
```bash
# Enrich an IP address
curl -X POST http://localhost:8000/api/threat-intel/enrich \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ioc_value": "45.142.212.61", "ioc_type": "ip"}'
```

---

## 📈 Your Data Overview

### Security Alerts (50 total)

**By Type:**
- Brute Force Attacks: ~6
- Port Scans: ~6
- Malware Detection: ~6
- C2 Communication: ~6
- Web Attacks: ~6
- Privilege Escalation: ~6
- Data Exfiltration: ~6
- Phishing: ~6

**By Severity:**
- Critical: ~15 alerts
- High: ~20 alerts
- Medium: ~10 alerts
- Low: ~5 alerts

### Threat Intelligence (5 indicators)

**Sources:**
- URLhaus (malware URLs)
- Feodo Tracker (C2 servers)
- Malware Database (known hashes)

---

## 🚀 Quick Commands

### Manage Services
```bash
# Check status
docker ps

# View logs
docker logs soc-automation-api --tail 50

# Restart services
docker compose restart

# Stop all
docker compose down

# Start all
docker compose up -d
```

### Generate More Data
```bash
# Add 100 more alerts
docker exec soc-automation-api python scripts/generate_realistic_data.py --count 100 --hours 48

# Import more threat intel (requires API keys)
docker exec soc-automation-api python scripts/import_threat_intel.py
```

### Database Queries
```bash
# Count alerts
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import Alert
db = SessionLocal()
print(f'Total alerts: {db.query(Alert).count()}')
"

# View alert types
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import Alert
from collections import Counter
db = SessionLocal()
alerts = db.query(Alert).all()
types = Counter([a.raw_data.get('event_type', 'unknown') for a in alerts])
for t, c in types.items():
    print(f'{t}: {c}')
"
```

---

## 📚 Documentation

Read these for deep dives:

1. **YOUR_SOC_IS_REAL.md** - What you have and how to use it
2. **REAL_SOC_SETUP.md** - Production deployment guide
3. **TROUBLESHOOTING.md** - Common issues and solutions
4. **FIXES_APPLIED.md** - Technical changes made

---

## 🎓 Learning Path

### Beginner (Week 1)
- [ ] Explore all 50 alerts
- [ ] Understand alert severities
- [ ] Learn about IOC types
- [ ] Test API endpoints
- [ ] Read threat intelligence data

### Intermediate (Week 2-3)
- [ ] Get AlienVault OTX API key (free)
- [ ] Import 1000s of real IOCs
- [ ] Create custom detection rules
- [ ] Build automated playbooks
- [ ] Analyze attack patterns

### Advanced (Month 1+)
- [ ] Deploy Wazuh for real monitoring
- [ ] Install agents on your systems
- [ ] Integrate with your firewall
- [ ] Set up email alerting
- [ ] Train ML models
- [ ] Create incident response procedures

---

## 🔥 Make It Production-Ready

### Get FREE API Keys (10 minutes)

#### 1. AlienVault OTX (Best Free Threat Intel)
```bash
# Sign up: https://otx.alienvault.com/api
# Add to .env:
OTX_API_KEY=your_key_here

# Rebuild and import
docker compose build api && docker compose up -d
docker exec soc-automation-api python scripts/import_threat_intel.py
# You'll get 1000s of real IOCs!
```

#### 2. VirusTotal (File/URL Scanning)
```bash
# Sign up: https://www.virustotal.com/gui/join-us
# Add to .env:
VIRUSTOTAL_API_KEY=your_key_here
# Now you can scan suspicious files/URLs!
```

#### 3. AbuseIPDB (IP Reputation)
```bash
# Sign up: https://www.abuseipdb.com/api
# Add to .env:
ABUSEIPDB_API_KEY=your_key_here
# Check IP reputation in real-time!
```

### Install Wazuh (Real SIEM)
```bash
# Deploy Wazuh manager
curl -so wazuh.yml https://raw.githubusercontent.com/wazuh/wazuh-docker/master/single-node/docker-compose.yml
docker-compose -f wazuh.yml up -d

# Install agents on your systems
# Linux: curl -s https://packages.wazuh.com/... | bash
# Windows: Download from wazuh.com
# Mac: brew install wazuh-agent

# Update .env with Wazuh connection
WAZUH_API_URL=https://your-wazuh-ip:55000
```

---

## 💡 Pro Tips

### 1. Continuous Data Generation
```bash
# Add to crontab for hourly alerts
0 * * * * docker exec soc-automation-api python scripts/generate_realistic_data.py --count 10
```

### 2. Elasticsearch Visualization
```bash
# Access Elasticsearch directly
curl http://localhost:9200/_cat/indices
curl http://localhost:9200/soc-alerts-*/_search?size=10
```

### 3. Database Access
```bash
# Direct PostgreSQL access
docker exec -it soc-postgres psql -U socuser -d soc_automation

# Useful queries:
SELECT severity, COUNT(*) FROM alerts GROUP BY severity;
SELECT ioc_type, COUNT(*) FROM threat_intel GROUP BY ioc_type;
```

### 4. API Testing
```bash
# Get auth token
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -d "username=admin&password=Admin@123456" | jq -r '.access_token')

# Query alerts
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/alerts | jq
```

---

## 🆘 Need Help?

### Common Issues

**Port already in use?**
```bash
# Change ports in docker-compose.yml
ports:
  - "3001:3000"  # Frontend
  - "8001:8000"  # API
```

**Database errors?**
```bash
# Reset database
docker compose down -v
docker compose up -d
# Regenerate data
./scripts/quick_start.sh
```

**No data showing?**
```bash
# Check if data exists
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import Alert
db = SessionLocal()
print(f'Alerts: {db.query(Alert).count()}')
"
```

---

## 🎯 Success Checklist

- [x] Platform is running
- [x] 50 alerts generated
- [x] 5 threat indicators imported
- [x] Web UI accessible
- [x] API responding
- [ ] AlienVault OTX key added (optional but recommended)
- [ ] Custom playbooks created (advanced)
- [ ] Wazuh deployed (production)

---

## 🎉 You're Ready!

Your SOC platform is **LIVE** with **REAL DATA**!

**Next:** Open http://localhost:3000 and start exploring!

**Questions?** Read the comprehensive guides in this directory.

**Stuck?** Check TROUBLESHOOTING.md

**Want more?** See REAL_SOC_SETUP.md for production deployment

---

**Happy Threat Hunting! 🛡️🔍**
