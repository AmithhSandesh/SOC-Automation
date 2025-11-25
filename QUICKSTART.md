# SOC Automation - Quick Reference Guide

## 🚀 Quick Start

```bash
# Clone and setup
git clone https://github.com/AmithhSandesh/SOC-Automation.git
cd SOC-Automation
./setup.sh
```

**Access:**

- 🌐 Web Interface: http://localhost:3000
- 📚 API Docs: http://localhost:8000/api/docs
- ❤️ Health Check: http://localhost:8000/health

**Login:**

- Username: `admin`
- Password: `Admin@123456`

## 📌 Essential Commands

### Docker Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose stop

# Restart service
docker-compose restart api

# Remove all containers
docker-compose down
```

### API Commands

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login \
  -d "username=admin&password=Admin@123456"

# Get alerts
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/siem/alerts

# Enrich IOC
curl -X POST http://localhost:8000/api/threat-intel/enrich \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"ioc_value":"192.168.1.1","ioc_type":"ip"}'
```

## 📖 Key Files

| File                 | Purpose                   |
| -------------------- | ------------------------- |
| `.env`               | Environment configuration |
| `docker-compose.yml` | Service orchestration     |
| `app/main.py`        | API application           |
| `app/config.py`      | Settings                  |
| `playbooks/*.yaml`   | SOAR playbooks            |
| `requirements.txt`   | Python dependencies       |

## 🔧 Configuration

### Required Environment Variables

```bash
# Security (Generate strong keys!)
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Database
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0

# Elasticsearch
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200

# Wazuh
WAZUH_API_URL=https://wazuh:55000
WAZUH_API_USERNAME=username
WAZUH_API_PASSWORD=password

# Threat Intelligence
MISP_URL=https://misp-server
MISP_API_KEY=your-key
VIRUSTOTAL_API_KEY=your-key
OTX_API_KEY=your-key

# TheHive
THEHIVE_URL=http://thehive:9000
THEHIVE_API_KEY=your-key
```

## 📊 API Endpoints

### Authentication

- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login

### SIEM

- `GET /api/siem/alerts` - Get Elasticsearch alerts
- `GET /api/siem/statistics` - Get statistics
- `GET /api/wazuh/alerts` - Get Wazuh alerts
- `GET /api/wazuh/agents` - Get agents

### Threat Intelligence

- `POST /api/threat-intel/enrich` - Enrich IOC
- `POST /api/threat-intel/enrich-alert` - Enrich alert

### SOAR

- `POST /api/playbooks/execute` - Execute playbook
- `POST /api/playbooks/create-template` - Create template

### Machine Learning

- `POST /api/ml/anomaly/detect` - Detect anomaly
- `POST /api/ml/classify` - Classify alert

### Correlation

- `POST /api/correlation/correlate` - Correlate event
- `GET /api/correlation/statistics` - Get stats
- `POST /api/correlation/rules` - Add rule

### Alerts

- `GET /api/alerts` - List alerts
- `GET /api/alerts/{id}` - Get alert
- `PUT /api/alerts/{id}/status` - Update status

## 🎭 Playbook Structure

```yaml
name: playbook_name
description: Playbook description
version: "1.0"
enabled: true

triggers:
  - type: alert
    conditions:
      severity: ["high", "critical"]

steps:
  - name: Step Name
    action: action_name
    parameters:
      param: value
    output_var: result
```

### Available Actions

- `enrich_ioc` - Enrich IOC
- `create_case` - Create case
- `add_observable` - Add observable
- `send_notification` - Send notification
- `isolate_host` - Isolate host
- `block_ip` - Block IP
- `quarantine_file` - Quarantine file
- `run_script` - Run script
- `wait` - Wait
- `conditional` - Conditional logic

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check database
docker-compose exec postgres psql -U socuser -d soc_automation

# Reset database
docker-compose down -v
docker-compose up -d
docker-compose exec api python -c "from app.database import init_db; init_db()"
```

### API Not Responding

```bash
# Check logs
docker-compose logs api

# Restart API
docker-compose restart api

# Check if running
docker-compose ps
```

### Celery Not Processing

```bash
# Check worker logs
docker-compose logs worker

# Check queue
docker-compose exec redis redis-cli LLEN celery

# Restart worker
docker-compose restart worker
```

## 📈 Monitoring

### Health Check

```bash
curl http://localhost:8000/health
```

### Metrics

```bash
curl http://localhost:9090/metrics
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api

# Last 100 lines
docker-compose logs --tail=100 api
```

## 🔒 Security Checklist

- [ ] Change default admin password
- [ ] Generate strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Enable SSL/TLS in production
- [ ] Secure API keys in secrets manager
- [ ] Configure firewall rules
- [ ] Enable rate limiting
- [ ] Regular security updates
- [ ] Monitor logs for suspicious activity

## 📚 Resources

- **Documentation**: `docs/` directory
- **API Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **Repository**: https://github.com/AmithhSandesh/SOC-Automation
- **Issues**: https://github.com/AmithhSandesh/SOC-Automation/issues

## 💡 Tips

1. **Use environment-specific configs**

   ```bash
   cp .env.example .env.production
   ```

2. **Scale workers**

   ```bash
   docker-compose up -d --scale worker=3
   ```

3. **Backup database**

   ```bash
   docker-compose exec postgres pg_dump -U socuser soc_automation > backup.sql
   ```

4. **Monitor resource usage**

   ```bash
   docker stats
   ```

5. **Clean up Docker**
   ```bash
   docker system prune -a
   ```

## 🎯 Common Use Cases

### Enrich suspicious IP

```python
import requests

response = requests.post(
    "http://localhost:8000/api/threat-intel/enrich",
    headers={"Authorization": f"Bearer {token}"},
    json={"ioc_value": "192.168.1.1", "ioc_type": "ip"}
)
print(response.json())
```

### Execute malware response

```python
response = requests.post(
    "http://localhost:8000/api/playbooks/execute",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "playbook_name": "malware_response",
        "context": {
            "alert": {
                "file_hash": "abc123...",
                "hostname": "laptop-01"
            }
        }
    }
)
```

### Check for anomalies

```python
response = requests.post(
    "http://localhost:8000/api/ml/anomaly/detect",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "severity": "high",
        "description": "Unusual activity",
        "timestamp": "2025-11-25T10:30:00Z"
    }
)
```

## 📞 Support

- **Email**: support@example.com
- **GitHub Issues**: Report bugs and request features
- **Documentation**: Check `docs/` directory
- **Community**: GitHub Discussions

---

**Version**: 1.0.0  
**Last Updated**: November 2025  
**License**: MIT
