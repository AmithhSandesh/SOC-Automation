# 🎉 SOC Automation Platform - Complete Setup Guide

Congratulations! Your SOC Automation Platform is ready with both backend API and frontend web interface.

## 📦 What You Have

### Backend (Python/FastAPI)

- ✅ SIEM Integration (Wazuh + Elasticsearch)
- ✅ Threat Intelligence (MISP, VirusTotal, OTX)
- ✅ SOAR Playbook Engine
- ✅ Machine Learning (Anomaly Detection + Classification)
- ✅ Case Management (TheHive)
- ✅ Real-time Correlation Engine
- ✅ REST API with JWT Authentication
- ✅ Async Task Processing (Celery)

### Frontend (React/TypeScript)

- ✅ Real-time Dashboard with Charts
- ✅ Alert Management Interface
- ✅ Threat Intelligence UI
- ✅ Playbook Execution Interface
- ✅ WebSocket Live Updates
- ✅ Responsive Design
- ✅ JWT Authentication

## 🚀 Quick Start (3 Steps)

### Step 1: Start All Services

```bash
cd /Users/amiths/SOC-Automation
docker-compose up -d
```

Wait 30 seconds for all services to initialize.

### Step 2: Access the Application

| Service           | URL                            | Purpose                       |
| ----------------- | ------------------------------ | ----------------------------- |
| **Web Interface** | http://localhost:3000          | Main UI Dashboard             |
| **API Docs**      | http://localhost:8000/api/docs | Interactive API Documentation |
| **Health Check**  | http://localhost:8000/health   | Backend Health Status         |

### Step 3: Login

**Default Credentials:**

- Username: `admin`
- Password: `Admin@123456`

⚠️ **Important:** Change the default password after first login!

## 🎯 What to Try First

### 1. Explore the Dashboard (2 minutes)

- View real-time metrics
- See alert trends chart
- Check system health indicators

### 2. Manage Alerts (3 minutes)

- Navigate to "Alerts" page
- Try filtering by severity
- Click an alert to see details
- Update alert status

### 3. Enrich an IOC (2 minutes)

- Go to "Threat Intel" page
- Enter an IP address: `8.8.8.8`
- Select "IP Address" type
- Click "Enrich IOC"
- View multi-source results

### 4. Execute a Playbook (3 minutes)

- Navigate to "Playbooks" page
- Select "Malware Response"
- Modify the JSON context if needed
- Click "Execute Playbook"
- Watch the execution status

## 🛠️ Development Setup

### Backend Development

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run backend with hot reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or use setup script
./setup.sh
```

### Frontend Development

```bash
cd frontend

# Run setup script
./setup-frontend.sh

# Or manually:
npm install
npm run dev
```

Frontend dev server: http://localhost:3000 (with hot reload)

## 📁 Project Structure

```
SOC-Automation/
├── frontend/                    # React UI
│   ├── src/
│   │   ├── pages/              # Page components
│   │   │   ├── Dashboard.tsx   # Main dashboard
│   │   │   ├── Alerts.tsx      # Alert list
│   │   │   ├── AlertDetail.tsx # Alert details
│   │   │   ├── ThreatIntelligence.tsx
│   │   │   ├── Playbooks.tsx
│   │   │   └── Login.tsx
│   │   ├── components/
│   │   │   └── Layout.tsx      # Main layout
│   │   ├── lib/
│   │   │   ├── api.ts          # API client
│   │   │   ├── websocket.ts    # WebSocket
│   │   │   └── utils.ts        # Utilities
│   │   └── store/
│   │       └── authStore.ts    # Auth state
│   ├── Dockerfile              # Frontend Docker
│   ├── nginx.conf              # Nginx config
│   └── package.json
│
├── app/                         # Python backend
│   ├── main.py                 # FastAPI app
│   ├── integrations/           # External integrations
│   ├── services/               # Business logic
│   ├── ml/                     # ML models
│   └── models.py               # Database models
│
├── playbooks/                   # SOAR playbooks
│   ├── malware_response.yaml
│   ├── brute_force_response.yaml
│   └── suspicious_activity_investigation.yaml
│
├── docker-compose.yml          # Full stack
├── Dockerfile                  # Backend Docker
├── requirements.txt            # Python deps
└── README.md
```

## 🔧 Configuration

### Environment Variables

**Backend (.env):**

```env
# Security
SECRET_KEY=your-secret-key-change-this
JWT_SECRET_KEY=your-jwt-secret-change-this

# Database
DATABASE_URL=postgresql://socuser:socpassword@localhost:5432/soc_automation

# Redis
REDIS_URL=redis://localhost:6379/0

# Elasticsearch
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200

# External APIs (optional)
MISP_URL=https://your-misp-server
MISP_API_KEY=your-misp-key
VIRUSTOTAL_API_KEY=your-virustotal-key
OTX_API_KEY=your-otx-key
THEHIVE_URL=http://your-thehive:9000
THEHIVE_API_KEY=your-thehive-key
```

**Frontend (.env):**

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## 📊 System Architecture

```
┌──────────────────────────────────────────────────────┐
│                    User Browser                       │
└────────────────────┬─────────────────────────────────┘
                     │ HTTP/WS
┌────────────────────▼─────────────────────────────────┐
│               React Frontend (Port 3000)              │
│  • Dashboard  • Alerts  • Threat Intel  • Playbooks  │
└────────────────────┬─────────────────────────────────┘
                     │ REST API
┌────────────────────▼─────────────────────────────────┐
│              FastAPI Backend (Port 8000)              │
│  • Auth  • SIEM  • TI  • SOAR  • ML  • Correlation  │
└──────┬────────┬────────┬────────┬───────────────────┘
       │        │        │        │
   ┌───▼──┐  ┌─▼──┐  ┌──▼───┐  ┌▼─────┐
   │ PG   │  │Redis│  │ ES   │  │Celery│
   │ DB   │  │Cache│  │ SIEM │  │Worker│
   └──────┘  └─────┘  └──────┘  └──────┘
```

## 🐳 Docker Services

When you run `docker-compose up -d`, the following services start:

| Service       | Port | Description         |
| ------------- | ---- | ------------------- |
| frontend      | 3000 | React UI with Nginx |
| api           | 8000 | FastAPI backend     |
| worker        | -    | Celery async worker |
| beat          | -    | Celery scheduler    |
| postgres      | 5432 | PostgreSQL database |
| redis         | 6379 | Redis cache/queue   |
| elasticsearch | 9200 | Elasticsearch SIEM  |

## 🔍 Monitoring & Logs

### View Service Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f frontend
docker-compose logs -f api
docker-compose logs -f worker

# Last 100 lines
docker-compose logs --tail=100 api
```

### Check Service Status

```bash
docker-compose ps
```

### Health Checks

- Backend: http://localhost:8000/health
- Metrics: http://localhost:9090/metrics

## 🧪 Testing

### Backend Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest

# With coverage
pytest --cov=app
```

### Frontend Tests

```bash
cd frontend

# Run tests (when implemented)
npm test

# Build check
npm run build
```

## 🚀 Production Deployment

### Option 1: Docker (Recommended)

```bash
# Build images
docker-compose build

# Start in production mode
docker-compose up -d

# Scale workers
docker-compose up -d --scale worker=3
```

### Option 2: Manual Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed guides on:

- Railway
- AWS ECS
- Azure App Service
- Kubernetes

## 🔐 Security Checklist

Before deploying to production:

- [ ] Change default admin password
- [ ] Generate strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Enable HTTPS/TLS
- [ ] Configure firewall rules
- [ ] Set up proper CORS origins
- [ ] Use environment-specific configs
- [ ] Enable rate limiting
- [ ] Set up log monitoring
- [ ] Configure backup strategy
- [ ] Review and harden security headers

## 📚 Documentation

| Document                                 | Purpose                 |
| ---------------------------------------- | ----------------------- |
| [README.md](README.md)                   | Main documentation      |
| [FRONTEND_SETUP.md](FRONTEND_SETUP.md)   | Frontend setup guide    |
| [frontend/README.md](frontend/README.md) | UI documentation        |
| [docs/API.md](docs/API.md)               | API reference           |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Deployment guide        |
| [CONTRIBUTING.md](CONTRIBUTING.md)       | Contribution guidelines |
| [QUICKSTART.md](QUICKSTART.md)           | Quick reference         |

## 🐛 Troubleshooting

### Frontend Issues

**Problem:** Frontend not loading

```bash
# Check if running
docker ps | grep frontend

# Restart frontend
docker-compose restart frontend

# View logs
docker-compose logs frontend
```

**Problem:** API connection failed

- Verify backend is running: `curl http://localhost:8000/health`
- Check VITE_API_URL in frontend/.env
- Check browser console for CORS errors

### Backend Issues

**Problem:** Database connection failed

```bash
# Check database
docker-compose exec postgres psql -U socuser -d soc_automation

# Reset database
docker-compose down -v
docker-compose up -d
```

**Problem:** Celery not processing tasks

```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker
```

### General Issues

**Problem:** Port already in use

```bash
# Check what's using the port
lsof -i :3000  # Frontend
lsof -i :8000  # Backend

# Stop the process or change port in docker-compose.yml
```

**Problem:** Docker build fails

```bash
# Clean everything
docker-compose down -v
docker system prune -a

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

## 🎓 Learning Resources

### Getting Started

1. Watch the dashboard update in real-time
2. Create test alerts using `scripts/generate_test_data.py`
3. Try enriching different IOC types
4. Execute playbooks with different contexts
5. Explore the API docs at /api/docs

### Advanced Usage

- Custom playbook creation
- ML model training
- Correlation rule customization
- Integration configuration
- API client development

## 🤝 Getting Help

- **GitHub Issues**: https://github.com/AmithhSandesh/SOC-Automation/issues
- **Documentation**: Check docs/ folder
- **API Questions**: Use /api/docs interactive interface
- **Community**: GitHub Discussions

## 🎉 Next Steps

Now that everything is set up:

1. ✅ Explore the web interface
2. ✅ Configure external integrations (MISP, VirusTotal, etc.)
3. ✅ Create custom playbooks for your use cases
4. ✅ Set up monitoring and alerts
5. ✅ Customize the UI theme and branding
6. ✅ Train ML models with your data
7. ✅ Deploy to production

## 📝 Notes

- **Development Mode**: Both frontend and backend have hot reload
- **Production Mode**: Use Docker Compose for full stack
- **API First**: Frontend consumes the REST API
- **WebSocket**: Real-time updates via Socket.IO
- **Authentication**: JWT tokens with localStorage

## ⭐ Features Roadmap

Current features are production-ready. Future enhancements:

- Advanced ML model tuning UI
- Custom dashboard widgets
- Multi-tenant support
- Advanced reporting
- Integration marketplace
- Playbook marketplace

---

**Enjoy your SOC Automation Platform! 🚀🛡️**

For questions or contributions, see [CONTRIBUTING.md](CONTRIBUTING.md)
