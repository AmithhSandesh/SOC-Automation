# 🔑 GET FREE API KEYS - Step by Step Guide

This guide will walk you through getting FREE API keys for real threat intelligence feeds. Takes about 15-20 minutes total!

---

## 🎯 Overview - What You'll Get

| Service            | What It Does                 | Free Tier  | Time Needed   |
| ------------------ | ---------------------------- | ---------- | ------------- |
| **AlienVault OTX** | 15+ threat intel feeds, IOCs | Unlimited  | 3 min         |
| **VirusTotal**     | File/URL malware scanning    | 4 req/min  | 2 min         |
| **AbuseIPDB**      | IP reputation checks         | 1000/day   | 2 min         |
| **URLhaus**        | Malware URLs                 | Public API | No key needed |
| **Feodo Tracker**  | Botnet C2 IPs                | Public API | No key needed |

**Total Time**: ~10 minutes to get all keys!

---

## 1️⃣ AlienVault OTX (BEST - Get This First!)

### Why Get This?

- **FREE unlimited access** to 15+ threat intelligence feeds
- 1000s of malicious IPs, domains, hashes, URLs
- Community-driven threat intelligence
- APT group indicators
- CVE information

### Step-by-Step Process:

#### Step 1: Create Account

1. Go to: **https://otx.alienvault.com/**
2. Click **"Sign Up"** in the top right
3. Fill in the form:
   ```
   Username: your_username
   Email: your_email@example.com
   Password: [strong password]
   ```
4. Click **"Create Account"**
5. Check your email and click the verification link

#### Step 2: Get Your API Key

1. Log in to OTX
2. Click your **username** in top right
3. Click **"Settings"** from dropdown
4. Click **"API Integration"** tab on the left
5. You'll see: **"Your OTX Key:"** followed by a long string
6. Click **"Copy"** button or select and copy the key

   **Example key format:**

   ```
   1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcd
   ```

#### Step 3: Add to Your SOC Platform

1. Open your terminal/command prompt
2. Navigate to your SOC-Automation directory:

   ```bash
   cd /Users/amiths/SOC-Automation
   ```

3. Edit the `.env` file:

   ```bash
   # Mac/Linux
   nano .env

   # Or use any text editor
   open -e .env
   ```

4. Find this line:

   ```
   OTX_API_KEY=your-otx-api-key
   ```

5. Replace with your actual key:

   ```
   OTX_API_KEY=1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcd
   ```

6. Save the file (Ctrl+O in nano, then Ctrl+X to exit)

#### Step 4: Activate It!

```bash
# Rebuild and restart with new API key
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
docker compose build api
docker compose up -d api

# Import threat intelligence (this will take 2-3 minutes)
docker exec soc-automation-api python scripts/import_threat_intel.py
```

#### Step 5: Verify It Works

```bash
# Check how many IOCs you got
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import ThreatIntel
db = SessionLocal()
otx_count = db.query(ThreatIntel).filter(ThreatIntel.source == 'AlienVault OTX').count()
print(f'✅ AlienVault OTX IOCs imported: {otx_count}')
"
```

**Success!** You should see hundreds or thousands of IOCs! 🎉

---

## 2️⃣ VirusTotal (File & URL Scanning)

### Why Get This?

- Scan suspicious files for malware
- Check URL reputation
- Get file hash analysis
- See detection results from 70+ antivirus engines

### Step-by-Step Process:

#### Step 1: Create Account

1. Go to: **https://www.virustotal.com/gui/join-us**
2. Click **"Sign up"**
3. You can sign up with:
   - Google account (fastest)
   - Email address
4. If using email, verify your account via email link

#### Step 2: Get API Key

1. Log in to VirusTotal
2. Click your **profile picture/avatar** in top right
3. Click **"API key"** from dropdown
4. You'll see your API key displayed
5. Click **"Copy"** button

   **Example key format:**

   ```
   a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6
   ```

#### Step 3: Add to Your SOC Platform

1. Edit the `.env` file:

   ```bash
   open -e .env
   ```

2. Find this line:

   ```
   VIRUSTOTAL_API_KEY=your-virustotal-api-key
   ```

3. Replace with your actual key:

   ```
   VIRUSTOTAL_API_KEY=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6
   ```

4. Save the file

#### Step 4: Restart Services

```bash
docker compose restart api
```

#### Step 5: Test It

```bash
# Test with a known malware hash (EICAR test file)
curl -X POST "http://localhost:8000/api/threat-intel/scan-hash" \
  -H "Content-Type: application/json" \
  -d '{"hash": "44d88612fea8a8f36de82e1278abb02f"}'
```

**Free Tier Limits:**

- 4 requests per minute
- 1000 requests per day
- Perfect for manual investigations!

---

## 3️⃣ AbuseIPDB (IP Reputation)

### Why Get This?

- Check if IPs are malicious
- Get confidence scores
- See abuse reports
- Identify attack sources

### Step-by-Step Process:

#### Step 1: Create Account

1. Go to: **https://www.abuseipdb.com/**
2. Click **"Sign Up"** in top right
3. Fill in registration form:
   ```
   Email: your_email@example.com
   Username: your_username
   Password: [strong password]
   ```
4. Agree to terms and click **"Register"**
5. Verify your email

#### Step 2: Get API Key

1. Log in to AbuseIPDB
2. Go to: **https://www.abuseipdb.com/account/api**
   - Or click your username → **"API"**
3. You'll see **"Your API Key v2"**
4. Click **"Create Key"** if you don't have one
5. Click **"Copy"** to copy your key

   **Example key format:**

   ```
   abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef12
   ```

#### Step 3: Add to Your SOC Platform

1. Edit the `.env` file:

   ```bash
   open -e .env
   ```

2. Add this line (add it anywhere in the file):

   ```
   ABUSEIPDB_API_KEY=your_actual_key_here
   ```

3. Save the file

#### Step 4: Restart Services

```bash
docker compose restart api
```

#### Step 5: Test It

```bash
# Check a known malicious IP
curl "http://localhost:8000/api/threat-intel/check-ip?ip=185.220.101.34"
```

**Free Tier Limits:**

- 1000 checks per day
- Great for investigating suspicious IPs!

---

## 4️⃣ URLhaus & Feodo Tracker (Already Working!)

### Good News! 🎉

These are **public APIs** that don't require API keys. They're already integrated and working in your platform!

**URLhaus** provides:

- Malware distribution URLs
- Active phishing sites
- Exploit kit URLs

**Feodo Tracker** provides:

- Botnet command & control servers
- Malware family information
- Active C2 infrastructure

**No action needed** - these are already importing data when you run:

```bash
docker exec soc-automation-api python scripts/import_threat_intel.py
```

---

## 🚀 QUICK SETUP - All At Once

### Get All Keys in 10 Minutes:

```bash
# 1. Get your API keys from websites above
#    - AlienVault OTX: https://otx.alienvault.com/
#    - VirusTotal: https://www.virustotal.com/gui/join-us
#    - AbuseIPDB: https://www.abuseipdb.com/

# 2. Edit your .env file
cd /Users/amiths/SOC-Automation
open -e .env

# 3. Add all three keys:
# OTX_API_KEY=your_otx_key_here
# VIRUSTOTAL_API_KEY=your_virustotal_key_here
# ABUSEIPDB_API_KEY=your_abuseipdb_key_here

# 4. Rebuild and restart
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
docker compose build api
docker compose up -d api

# 5. Import ALL the threat intelligence!
docker exec soc-automation-api python scripts/import_threat_intel.py

# 6. Check your results
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import ThreatIntel
db = SessionLocal()
total = db.query(ThreatIntel).count()
by_source = {}
for ti in db.query(ThreatIntel).all():
    by_source[ti.source] = by_source.get(ti.source, 0) + 1
print(f'✅ Total IOCs: {total}')
for source, count in by_source.items():
    print(f'   - {source}: {count}')
"
```

---

## 📊 What You'll Get After Setup

### Before (without API keys):

- 5 threat indicators
- Limited detection capability

### After (with all API keys):

- **1000s of threat indicators**
- Real-time file scanning
- IP reputation checks
- Malware URL detection
- C2 server identification
- APT group indicators

**Your SOC becomes 100x more powerful!** 🔥

---

## 🎯 Verification Checklist

After adding all API keys, verify everything works:

```bash
# 1. Check API keys are loaded
docker exec soc-automation-api python -c "
from app.config import settings
print('OTX Key:', 'SET ✅' if settings.OTX_API_KEY != 'your-otx-api-key' else 'NOT SET ❌')
print('VirusTotal Key:', 'SET ✅' if settings.VIRUSTOTAL_API_KEY != 'your-virustotal-api-key' else 'NOT SET ❌')
"

# 2. Check IOC count
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import ThreatIntel
db = SessionLocal()
print(f'Total IOCs: {db.query(ThreatIntel).count()}')
"

# 3. Test threat enrichment
# Login to http://localhost:3000
# Go to Threat Intelligence page
# Try enriching an IP: 185.220.101.34
```

---

## 🆘 Troubleshooting

### "Invalid API key" Error

**AlienVault OTX:**

- Make sure you copied the entire key (64 characters)
- No spaces before or after the key
- Key should look like: `1234567890abcdef...` (hexadecimal)

**VirusTotal:**

- Key is longer (64+ characters)
- Make sure account is verified via email
- Check API quota at: https://www.virustotal.com/gui/user/YOUR_USERNAME/apikey

**AbuseIPDB:**

- Key is 80 characters long
- Must create the key in API settings
- Check daily quota at: https://www.abuseipdb.com/account

### "No IOCs imported" After Running Script

```bash
# Check logs for errors
docker logs soc-automation-api --tail 50

# Try importing again
docker exec soc-automation-api python scripts/import_threat_intel.py

# Check if keys are actually set
docker exec soc-automation-api env | grep API_KEY
```

### Keys Not Loading

```bash
# Rebuild completely
docker compose down
docker compose build api
docker compose up -d

# Wait 10 seconds for startup
sleep 10

# Try import again
docker exec soc-automation-api python scripts/import_threat_intel.py
```

---

## 💡 Pro Tips

### 1. Rate Limit Management

**VirusTotal** (4 req/min):

- Use for manual investigations only
- Don't scan every file automatically
- Cache results to avoid duplicate scans

**AbuseIPDB** (1000/day):

- ~42 checks per hour
- Good for investigating alerts
- Check suspicious IPs only

**AlienVault OTX** (unlimited):

- Import daily for latest IOCs
- Set up cron job for automatic updates

### 2. Automatic Daily Updates

Add to your crontab to update threat intel daily:

```bash
# Edit crontab
crontab -e

# Add this line (runs at 3 AM daily)
0 3 * * * cd /Users/amiths/SOC-Automation && docker exec soc-automation-api python scripts/import_threat_intel.py >> /var/log/soc-threat-import.log 2>&1
```

### 3. Monitor API Usage

Create a monitoring script:

```bash
# Check API quotas
docker exec soc-automation-api python -c "
from app.integrations.virustotal import vt_client
from app.integrations.abuseipdb import abuse_client

print('VirusTotal quota: Check at https://www.virustotal.com/gui/user/YOUR_USERNAME/apikey')
print('AbuseIPDB quota: Check at https://www.abuseipdb.com/account/api')
print('OTX: Unlimited ✅')
"
```

---

## 🎓 Next Steps After Getting APIs

### Level Up Your SOC:

1. **Generate More Alerts** (5 min)

   ```bash
   docker exec soc-automation-api python scripts/generate_realistic_data.py --count 200 --hours 48
   ```

2. **Test Enrichment** (10 min)

   - Go to Alerts page
   - Click on any alert with an IP address
   - Click "Enrich" to get threat intelligence
   - See real-time data from your APIs!

3. **Set Up Wazuh** (30 min)

   - Deploy Wazuh SIEM: https://documentation.wazuh.com/
   - Install agents on your systems
   - Get REAL security events from YOUR infrastructure

4. **Create Custom Playbooks** (20 min)
   - Automate responses to threats
   - Block malicious IPs automatically
   - Send alerts to Slack/Email

---

## 📈 Success Metrics

After getting all APIs, you should have:

- ✅ 1000+ threat indicators (vs 5 before)
- ✅ Real-time file scanning capability
- ✅ IP reputation checking
- ✅ Malware URL detection
- ✅ C2 server identification
- ✅ APT group indicators
- ✅ CVE information

**Your SOC is now powered by REAL threat intelligence!** 🚀

---

## 📞 Need Help?

### Resources:

- **AlienVault OTX Docs**: https://otx.alienvault.com/api
- **VirusTotal API Docs**: https://developers.virustotal.com/reference
- **AbuseIPDB API Docs**: https://docs.abuseipdb.com/

### Common Issues:

- Check `TROUBLESHOOTING.md` for solutions
- View logs: `docker logs soc-automation-api`
- Test API connectivity from platform

### Community:

- AlienVault OTX Community: https://otx.alienvault.com/browse/pulses
- r/cybersecurity: Reddit community
- GitHub Issues: Report problems

---

## 🎉 You're Done!

Once you've added all the API keys:

1. Your SOC has REAL threat intelligence
2. You can scan files/URLs for malware
3. You can check IP reputations
4. You get daily updates of new threats

**Welcome to real-world threat hunting!** 🛡️

---

**Questions?** Check the other guides:

- `START_HERE.md` - Quick start
- `YOUR_SOC_IS_REAL.md` - What you have
- `REAL_SOC_SETUP.md` - Production setup

**Happy Hunting!** 🎯
