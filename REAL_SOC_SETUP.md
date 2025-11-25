# Real SOC Platform Setup Guide

## 🎯 Overview

This guide will help you transform your SOC platform into a production-ready security operations center with real-time threat detection.

## 📋 Table of Contents

1. [Real Data Sources](#real-data-sources)
2. [Setup Options](#setup-options)
3. [Integration Guide](#integration-guide)
4. [Threat Detection](#threat-detection)
5. [Testing & Validation](#testing-validation)

---

## 🔌 Real Data Sources

### Option 1: Quick Start (Simulated Real Data)

**Perfect for testing and development**

- Generate realistic security events based on real attack patterns
- Simulate network traffic, failed logins, malware detection
- Use real IOCs from threat intelligence feeds

### Option 2: Real Infrastructure Monitoring

**Production-ready monitoring**

- Monitor your actual network traffic
- Collect logs from servers, firewalls, endpoints
- Real-time threat detection and response

---

## 🚀 Setup Options

### A. Simulated Real-World Data (Recommended for Learning)

#### 1. Enable Real Threat Intelligence

```bash
# Get FREE API keys:
# - AlienVault OTX: https://otx.alienvault.com/api
# - VirusTotal: https://www.virustotal.com/gui/join-us
# - AbuseIPDB: https://www.abuseipdb.com/api

# Update .env file
OTX_API_KEY=your_real_otx_key
VIRUSTOTAL_API_KEY=your_real_virustotal_key
ABUSEIPDB_API_KEY=your_real_abuseipdb_key
```

#### 2. Run Realistic Data Generator

```bash
# Generate realistic security events
python scripts/generate_realistic_data.py --events 1000 --duration 24h

# Simulate real attacks
python scripts/simulate_attacks.py --scenario brute_force
python scripts/simulate_attacks.py --scenario malware_detection
python scripts/simulate_attacks.py --scenario port_scan
```

#### 3. Import Real Threat Data

```bash
# Import latest IOCs from threat feeds
python scripts/import_threat_intel.py --source otx --days 7
python scripts/import_threat_intel.py --source abuse_ipdb --days 1
```

### B. Real Infrastructure Monitoring

#### 1. Install Wazuh Manager (Free & Open Source)

```bash
# Docker deployment (easiest)
curl -so docker-compose-wazuh.yml https://raw.githubusercontent.com/wazuh/wazuh-docker/master/single-node/docker-compose.yml
docker-compose -f docker-compose-wazuh.yml up -d

# Access Wazuh UI: https://localhost:443
# Default credentials: admin / SecretPassword
```

#### 2. Install Wazuh Agents on Your Systems

```bash
# Linux
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | gpg --no-default-keyring --keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import
echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" | tee -a /etc/apt/sources.list.d/wazuh.list
apt-get update
apt-get install wazuh-agent

# Configure agent
echo "WAZUH_MANAGER='YOUR_MANAGER_IP'" > /var/ossec/etc/ossec.conf
systemctl start wazuh-agent

# Windows
# Download and install from: https://packages.wazuh.com/4.x/windows/wazuh-agent-4.x.msi
```

#### 3. Monitor Your Network

```bash
# Capture network traffic
python scripts/network_monitor.py --interface eth0 --duration 24h

# Monitor specific services
python scripts/service_monitor.py --services web,ssh,ftp --alerts high
```

---

## 🔧 Integration Guide

### 1. Threat Intelligence Feeds

#### AlienVault OTX (FREE)

```python
# Already integrated! Just add your API key
# Get 15+ threat intelligence feeds automatically
# - Malicious IPs
# - Malware hashes
# - Suspicious domains
# - CVE information
```

#### VirusTotal (FREE tier: 4 requests/min)

```python
# Add to .env
VIRUSTOTAL_API_KEY=your_key

# Automatic file/URL scanning
# Hash reputation checks
# Domain/IP reputation
```

#### AbuseIPDB (FREE tier: 1000 checks/day)

```python
# Add to .env
ABUSEIPDB_API_KEY=your_key

# IP reputation checks
# Report malicious IPs
# Get confidence scores
```

### 2. Log Collection

#### System Logs

```bash
# Configure rsyslog to send to SOC platform
echo "*.* @@localhost:5514" >> /etc/rsyslog.conf
systemctl restart rsyslog
```

#### Web Server Logs

```bash
# Apache
CustomLog "|/path/to/send_to_soc.sh" combined

# Nginx
access_log syslog:server=localhost:5514,tag=nginx_access combined;
error_log syslog:server=localhost:5514,tag=nginx_error;
```

#### Firewall Logs

```bash
# iptables
iptables -A INPUT -j LOG --log-prefix "FIREWALL-INPUT: " --log-level 4

# pfSense/OPNsense: Configure remote syslog to SOC platform IP
```

### 3. Real-Time Monitoring

#### Network Traffic Analysis

```python
# Capture and analyze network packets
from scapy.all import sniff, IP, TCP
import asyncio

def packet_handler(packet):
    if IP in packet and TCP in packet:
        # Detect suspicious patterns
        if packet[TCP].flags == 'S':  # SYN scan
            alert_suspicious_activity(packet[IP].src)
```

#### Failed Login Detection

```python
# Monitor /var/log/auth.log or Windows Event Logs
# Detect brute force attempts
# Trigger automatic response (block IP)
```

---

## 🎯 Threat Detection Use Cases

### 1. Brute Force Attack Detection

```yaml
Detection:
  - Monitor failed login attempts
  - Threshold: 5 failures in 5 minutes
  - Action: Block IP, create alert, notify SOC

Response:
  - Automatic IP blocking via firewall
  - Create incident ticket
  - Enrich with threat intelligence
  - Email notification to security team
```

### 2. Malware Detection

```yaml
Detection:
  - File hash checking against VirusTotal
  - Suspicious process behavior
  - Unusual network connections

Response:
  - Quarantine file
  - Kill malicious process
  - Create forensic snapshot
  - Alert security team
```

### 3. Port Scan Detection

```yaml
Detection:
  - Multiple connection attempts to different ports
  - Threshold: 10+ ports in 10 seconds

Response:
  - Block source IP
  - Analyze scanner fingerprint
  - Create alert with details
```

### 4. Data Exfiltration

```yaml
Detection:
  - Unusual outbound traffic volume
  - Connections to known malicious IPs
  - DNS tunneling patterns

Response:
  - Block connection
  - Capture network traffic
  - Alert on sensitive data access
```

---

## 🧪 Testing & Validation

### 1. Test Threat Detection

```bash
# Simulate brute force attack
python scripts/test_detection.py --attack brute_force --target localhost

# Simulate port scan
python scripts/test_detection.py --attack port_scan --target 192.168.1.1

# Simulate malware download
python scripts/test_detection.py --attack malware --hash known_bad_hash
```

### 2. Validate Integrations

```bash
# Test threat intelligence enrichment
curl -X POST http://localhost:8000/api/threat-intel/enrich \
  -H "Content-Type: application/json" \
  -d '{"ioc_value": "8.8.8.8", "ioc_type": "ip"}'

# Test alert creation
curl -X POST http://localhost:8000/api/alerts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d @test_alert.json
```

### 3. Monitor Dashboard

```bash
# Access web UI
open http://localhost:3000

# Login with admin credentials
# Check real-time alerts
# View threat intelligence data
# Monitor playbook executions
```

---

## 📊 Real Data Sources You Can Use RIGHT NOW

### Free Threat Intelligence

1. **AlienVault OTX** - Free, unlimited access
2. **VirusTotal** - 4 req/min free
3. **AbuseIPDB** - 1000 checks/day free
4. **URLhaus** - Free malware URL database
5. **Feodo Tracker** - Free botnet C2 IPs

### Your Own Infrastructure

1. **System Logs** - /var/log/\* on Linux
2. **Windows Event Logs** - Security, Application, System
3. **Firewall Logs** - iptables, pfSense, FortiGate
4. **Web Server Logs** - Apache, Nginx access/error logs
5. **Network Traffic** - Capture via tcpdump/Wireshark

### Public Datasets (for testing)

1. **CICIDS2017** - Realistic network attack dataset
2. **UNSW-NB15** - Modern network security dataset
3. **KDD Cup 99** - Classic intrusion detection dataset
4. **ADFA-LD** - Linux HIDS dataset
5. **CTU-13** - Botnet traffic dataset

---

## 🎓 Next Steps

### 1. Start Small (Day 1)

```bash
1. Get AlienVault OTX API key (5 minutes)
2. Run realistic data generator (10 minutes)
3. View alerts in dashboard (immediate)
4. Test threat enrichment (5 minutes)
```

### 2. Add Real Monitoring (Week 1)

```bash
1. Install Wazuh agent on 1-2 systems
2. Configure log forwarding
3. Set up correlation rules
4. Create custom playbooks
```

### 3. Production Ready (Month 1)

```bash
1. Deploy agents across infrastructure
2. Tune detection rules
3. Integrate with existing tools
4. Train ML models on your data
5. Set up 24/7 monitoring
```

---

## 🆘 Getting Help

### Documentation

- **Wazuh**: https://documentation.wazuh.com/
- **Elasticsearch**: https://www.elastic.co/guide/
- **AlienVault OTX**: https://otx.alienvault.com/api

### Community

- GitHub Issues: Report problems
- Discord: Real-time help
- Security Forums: Best practices

---

## 🚨 Security Recommendations

1. **Change Default Credentials** - Update all passwords
2. **Enable HTTPS** - Use SSL certificates
3. **Restrict Access** - Firewall rules, VPN
4. **Regular Updates** - Keep software patched
5. **Backup Data** - Regular database backups
6. **Monitor the Monitor** - SOC platform health checks

---

## 📝 License & Disclaimer

This platform is for **authorized security monitoring only**.  
Only monitor systems you own or have permission to monitor.  
Unauthorized access to computer systems is illegal.

**Use responsibly. Stay legal. Stay ethical.**
