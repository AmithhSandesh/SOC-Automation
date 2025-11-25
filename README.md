# SOC Automation Platform

A comprehensive Security Operations Center (SOC) automation platform with a modern web interface, designed for research and production use. This system integrates SIEM, Threat Intelligence, SOAR playbooks, Machine Learning, and real-time correlation to automate security operations.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11-blue)
![React](https://img.shields.io/badge/react-18-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 🌟 New: Web Interface Available!

The platform now includes a modern, responsive web-based user interface built with React. Access it at `http://localhost:3000` after running `docker-compose up -d`.

👉 **[Frontend Setup Guide](FRONTEND_SETUP.md)** | **[UI Documentation](frontend/README.md)**

## 🎯 Features

### ✅ SIEM Integration

- **Wazuh API Integration** - Full integration with Wazuh security platform
- **Elasticsearch/ELK Stack** - Alert ingestion, querying, and analytics
- **Real-time Alert Monitoring** - Continuous monitoring of security events
- **Advanced Search & Filtering** - Query alerts with complex filters

### ✅ Threat Intelligence

- **MISP Integration** - Threat sharing and IOC management
- **VirusTotal API** - File, IP, domain, and URL reputation checks
- **AlienVault OTX** - Open Threat Exchange intelligence
- **Automated Enrichment** - Multi-source IOC enrichment with verdict calculation
- **IOC Extraction** - Automatic extraction from alerts

### ✅ SOAR (Security Orchestration, Automation and Response)

- **Playbook Engine** - YAML-based playbook definitions
- **Automated Response** - Trigger-based automation
- **Pre-built Playbooks** - Malware response, brute force, investigations
- **Action Library** - Enrichment, case creation, isolation, blocking, notifications
- **Context-aware Execution** - Variable resolution and conditional logic

### ✅ Machine Learning

- **Anomaly Detection** - Isolation Forest-based anomaly detection
- **Alert Classification** - Random Forest classifier for alert categorization
- **Automated Training** - Scheduled model retraining
- **Real-time Scoring** - Inline ML analysis of alerts

### ✅ Case Management

- **TheHive Integration** - Full case management capabilities
- **Automated Case Creation** - Cases created from playbooks
- **Observable Management** - Add IOCs and artifacts
- **Task Management** - Automated task creation and assignment

### ✅ Real-time Correlation

- **Multi-source Correlation** - Correlate events across sources
- **Custom Rules** - Define correlation rules with conditions
- **Time-windowed Analysis** - Configurable correlation windows
- **Incident Generation** - Automatic incident creation

### ✅ REST API

- **FastAPI Framework** - High-performance async API
- **JWT Authentication** - Secure token-based auth
- **40+ Endpoints** - Comprehensive API coverage
- **OpenAPI Documentation** - Auto-generated API docs
- **Prometheus Metrics** - Built-in monitoring

### ✅ Web Interface (NEW!)

- **React Dashboard** - Real-time metrics and visualizations
- **Alert Management UI** - Search, filter, manage alerts
- **Threat Intel Interface** - IOC enrichment with visual results
- **Playbook Execution** - Run SOAR workflows from UI
- **Responsive Design** - Works on desktop and mobile
- **Live Updates** - WebSocket-based real-time notifications
- **Comprehensive Endpoints** - Full CRUD operations
- **API Documentation** - Auto-generated OpenAPI docs
- **Rate Limiting** - Configurable request limits

### ✅ Production Ready

- **Docker Support** - Full containerization
- **Docker Compose** - Multi-container orchestration
- **Railway Deployment** - Cloud deployment configs
- **Celery Workers** - Async task processing
- **PostgreSQL Database** - Reliable data storage
- **Redis Cache** - High-performance caching
- **Prometheus Metrics** - Monitoring and observability
- **Structured Logging** - JSON logging with context

## 📋 Table of Contents

- [Architecture](#-architecture)
- [Requirements](#-requirements)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Playbooks](#-playbooks)
- [Deployment](#-deployment)
- [Development](#-development)
- [Contributing](#-contributing)
- [License](#-license)

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         SOC Automation Platform                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │  FastAPI    │───▶│  Celery      │───▶│  PostgreSQL  │      │
│  │  REST API   │    │  Workers     │    │  Database    │      │
│  └─────────────┘    └──────────────┘    └──────────────┘      │
│         │                    │                                   │
│         │                    │                                   │
│  ┌──────▼────────────────────▼─────────────────────┐           │
│  │           Integration Layer                      │           │
│  ├──────────────────────────────────────────────────┤           │
│  │  SIEM        │  Threat Intel  │  Case Mgmt      │           │
│  │  - Wazuh     │  - MISP        │  - TheHive      │           │
│  │  - Elastic   │  - VirusTotal  │                 │           │
│  │              │  - OTX         │                 │           │
│  └──────────────────────────────────────────────────┘           │
│         │                    │                                   │
│  ┌──────▼────────────────────▼─────────────────────┐           │
│  │           Processing Layer                       │           │
│  ├──────────────────────────────────────────────────┤           │
│  │  ML Models   │  Correlation  │  SOAR Engine     │           │
│  │  - Anomaly   │  - Rules      │  - Playbooks     │           │
│  │  - Classifier│  - Events     │  - Actions       │           │
│  └──────────────────────────────────────────────────┘           │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 💻 Requirements

### System Requirements

- Python 3.11+
- Docker & Docker Compose (for containerized deployment)
- PostgreSQL 15+
- Redis 7+
- Elasticsearch 8+ (for SIEM integration)

### External Services (Required)

- **Wazuh** - Security monitoring platform
- **MISP** - Threat intelligence platform
- **TheHive** - Case management platform

### API Keys (Required)

- VirusTotal API Key
- AlienVault OTX API Key

## 🚀 Installation

### Method 1: Docker Compose (Recommended)

1. **Clone the repository**

```bash
git clone https://github.com/AmithhSandesh/SOC-Automation.git
cd SOC-Automation
```

2. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your configuration
nano .env
```

3. **Start the services**

```bash
docker-compose up -d
```

4. **Initialize the database**

```bash
docker-compose exec api python -c "from app.database import init_db; init_db()"
```

5. **Access the API**

- API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs
- Metrics: http://localhost:9090/metrics

### Method 2: Manual Installation

1. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure environment**

```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Set up database**

```bash
# Create PostgreSQL database
createdb soc_automation

# Initialize tables
python -c "from app.database import init_db; init_db()"
```

5. **Start services**

```bash
# Terminal 1: API Server
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 2: Celery Worker
celery -A app.tasks.celery_app worker --loglevel=info

# Terminal 3: Celery Beat (Scheduler)
celery -A app.tasks.celery_app beat --loglevel=info
```

## ⚙️ Configuration

### Environment Variables

Edit `.env` file with your configuration:

```bash
# Application Settings
APP_NAME=SOC-Automation
ENVIRONMENT=production
DEBUG=False

# Security
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/soc_automation
REDIS_URL=redis://localhost:6379/0

# Elasticsearch
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200
ELASTICSEARCH_USERNAME=elastic
ELASTICSEARCH_PASSWORD=changeme

# Wazuh
WAZUH_API_URL=https://your-wazuh-server:55000
WAZUH_API_USERNAME=wazuh
WAZUH_API_PASSWORD=wazuh

# MISP
MISP_URL=https://your-misp-server
MISP_API_KEY=your-misp-api-key

# VirusTotal
VIRUSTOTAL_API_KEY=your-virustotal-api-key

# AlienVault OTX
OTX_API_KEY=your-otx-api-key

# TheHive
THEHIVE_URL=http://your-thehive-server:9000
THEHIVE_API_KEY=your-thehive-api-key

# Machine Learning
ANOMALY_THRESHOLD=0.85
CLASSIFICATION_THRESHOLD=0.75

# SOAR
ENABLE_AUTO_RESPONSE=True

# Correlation
CORRELATION_WINDOW_SECONDS=300
CORRELATION_THRESHOLD=3
```

## 📚 Usage

### Authentication

1. **Register a user**

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "analyst",
    "email": "analyst@example.com",
    "password": "SecurePassword123!"
  }'
```

2. **Login**

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -d "username=analyst&password=SecurePassword123!"
```

3. **Use the token**

```bash
TOKEN="your-jwt-token"
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/alerts"
```

### Fetch SIEM Alerts

```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/siem/alerts?time_range=24&size=50"
```

### Enrich an IOC

```bash
curl -X POST "http://localhost:8000/api/threat-intel/enrich" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "ioc_value": "192.168.1.100",
    "ioc_type": "ip",
    "sources": ["misp", "virustotal", "otx"]
  }'
```

### Execute a Playbook

```bash
curl -X POST "http://localhost:8000/api/playbooks/execute" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "playbook_name": "malware_response",
    "context": {
      "alert": {
        "alert_id": "alert-12345",
        "title": "Malware Detected",
        "severity": "critical",
        "file_hash": "d41d8cd98f00b204e9800998ecf8427e",
        "source_ip": "192.168.1.100",
        "hostname": "workstation-01"
      }
    }
  }'
```

### Detect Anomalies

```bash
curl -X POST "http://localhost:8000/api/ml/anomaly/detect" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "severity": "high",
    "description": "Unusual network traffic pattern detected",
    "rule_level": 12,
    "timestamp": "2025-11-25T10:30:00Z"
  }'
```

## 📖 API Documentation

Full API documentation is available at:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### Key Endpoints

#### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login

#### SIEM

- `GET /api/siem/alerts` - Get Elasticsearch alerts
- `GET /api/siem/statistics` - Get SIEM statistics
- `GET /api/wazuh/alerts` - Get Wazuh alerts
- `GET /api/wazuh/agents` - Get Wazuh agents

#### Threat Intelligence

- `POST /api/threat-intel/enrich` - Enrich IOC
- `POST /api/threat-intel/enrich-alert` - Enrich alert

#### SOAR

- `POST /api/playbooks/execute` - Execute playbook
- `POST /api/playbooks/create-template` - Create playbook template

#### Machine Learning

- `POST /api/ml/anomaly/detect` - Detect anomaly
- `POST /api/ml/classify` - Classify alert

#### Correlation

- `POST /api/correlation/correlate` - Correlate event
- `GET /api/correlation/statistics` - Get statistics
- `POST /api/correlation/rules` - Add rule

#### Alert Management

- `GET /api/alerts` - List alerts
- `GET /api/alerts/{id}` - Get alert details
- `PUT /api/alerts/{id}/status` - Update status

#### Case Management

- `GET /api/cases` - List cases

## 🎭 Playbooks

### Built-in Playbooks

1. **malware_response.yaml** - Automated malware incident response

   - Enriches file hashes and IPs
   - Creates TheHive case
   - Quarantines files
   - Isolates infected hosts

2. **brute_force_response.yaml** - Brute force attack response

   - Enriches attacker IP
   - Creates case
   - Blocks attacker IP
   - Sends notifications

3. **suspicious_activity_investigation.yaml** - Investigation workflow
   - Enriches IOCs
   - Creates investigation case
   - Adds observables
   - Notifies analysts

### Creating Custom Playbooks

Create a YAML file in `playbooks/`:

```yaml
name: custom_playbook
description: My custom playbook
version: "1.0"
enabled: true

triggers:
  - type: alert
    conditions:
      severity: ["critical"]

steps:
  - name: Step Name
    action: action_name
    parameters:
      param1: value1
      param2: $context.alert.field
    output_var: result_var
```

### Available Actions

- `enrich_ioc` - Enrich IOC with threat intelligence
- `create_case` - Create TheHive case
- `add_observable` - Add observable to case
- `send_notification` - Send notification
- `isolate_host` - Isolate host from network
- `block_ip` - Block IP address
- `quarantine_file` - Quarantine malicious file
- `run_script` - Execute remediation script
- `wait` - Wait for duration
- `conditional` - Conditional execution

## 🚢 Deployment

### Railway Deployment

1. **Install Railway CLI**

```bash
npm install -g @railway/cli
```

2. **Login to Railway**

```bash
railway login
```

3. **Initialize project**

```bash
railway init
```

4. **Add environment variables**

```bash
railway variables set DATABASE_URL=postgresql://...
railway variables set REDIS_URL=redis://...
# Add all required variables
```

5. **Deploy**

```bash
railway up
```

### Docker Deployment

Build and push to registry:

```bash
docker build -t soc-automation:latest .
docker tag soc-automation:latest your-registry/soc-automation:latest
docker push your-registry/soc-automation:latest
```

### Kubernetes Deployment

Deploy using kubectl:

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

## 🔧 Development

### Project Structure

```
SOC-Automation/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database setup
│   ├── models.py            # SQLAlchemy models
│   ├── auth.py              # Authentication
│   ├── logger.py            # Logging setup
│   ├── tasks.py             # Celery tasks
│   ├── integrations/        # External integrations
│   │   ├── elasticsearch.py
│   │   ├── wazuh.py
│   │   ├── misp_client.py
│   │   ├── virustotal.py
│   │   ├── otx.py
│   │   └── thehive.py
│   ├── services/            # Business logic
│   │   ├── threat_intel.py
│   │   ├── playbook.py
│   │   └── correlation.py
│   └── ml/                  # Machine learning
│       └── models.py
├── playbooks/               # SOAR playbooks
├── models/                  # ML model storage
├── logs/                    # Application logs
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

### Running Tests

```bash
pytest tests/ -v --cov=app
```

### Code Quality

```bash
# Format code
black app/

# Lint
flake8 app/

# Type checking
mypy app/
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Wazuh Security Platform
- Elasticsearch & Kibana
- MISP Project
- TheHive Project
- VirusTotal
- AlienVault OTX
- FastAPI Framework
- Celery Project

## 📞 Support

For issues and questions:

- GitHub Issues: https://github.com/AmithhSandesh/SOC-Automation/issues
- Email: support@example.com

## 📊 Metrics & Monitoring

Prometheus metrics available at `/metrics`:

- Request counts and latencies
- Task execution metrics
- Alert processing statistics
- ML model performance

## 🔐 Security

- JWT-based authentication
- SSL/TLS support
- API rate limiting
- Input validation
- Secure credential storage

## 🎓 Research & Academic Use

This platform is designed for SOC automation research. Citation:

```bibtex
@software{soc_automation_2025,
  title={SOC Automation Platform},
  author={Your Name},
  year={2025},
  url={https://github.com/AmithhSandesh/SOC-Automation}
}
```

---

Built with ❤️ for Security Operations Research
