# SOC Automation Platform - Frontend Setup

## 🚀 Quick Start Guide

The SOC Automation Platform now includes a modern web-based user interface!

### Access the Application

1. **Start all services:**

```bash
docker-compose up -d
```

2. **Open your browser:**

- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/api/docs

3. **Login with default credentials:**

- Username: `admin`
- Password: `Admin@123456`

### What's Included

#### Frontend Stack

- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **React Router** for navigation
- **TanStack Query** for data fetching
- **Chart.js** for visualizations
- **Socket.IO** for real-time updates

#### Features

- 📊 **Real-time Dashboard** - Live metrics and charts
- 🔔 **Alert Management** - Search, filter, and manage alerts
- 🛡️ **Threat Intelligence** - IOC enrichment interface
- 🤖 **Playbook Execution** - Run SOAR workflows
- 📱 **Responsive Design** - Works on all devices
- 🔄 **Live Updates** - WebSocket notifications

### Development Setup

#### Backend

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run backend API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend

# Install Node dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at http://localhost:3000 with hot reload.

### Building for Production

#### Build Frontend

```bash
cd frontend
npm run build
```

#### Build Docker Images

```bash
# Build frontend
docker build -t soc-frontend ./frontend

# Build backend
docker build -t soc-backend .
```

### Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│   Browser   │────▶│   Nginx     │────▶│   FastAPI    │
│  (React UI) │◀────│  (Port 80)  │◀────│  (Port 8000) │
└─────────────┘     └─────────────┘     └──────────────┘
       │                                        │
       └──────────── WebSocket ─────────────────┘
```

### Environment Variables

#### Frontend (.env)

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

#### Backend (.env)

```env
# Existing backend variables
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
# Add CORS for frontend
CORS_ORIGINS=http://localhost:3000,http://localhost
```

### Troubleshooting

**Frontend not loading?**

- Check if port 3000 is available
- Verify backend is running on port 8000
- Check browser console for errors

**API connection failed?**

- Verify `VITE_API_URL` in frontend/.env
- Check CORS settings in backend
- Ensure backend health: curl http://localhost:8000/health

**WebSocket not connecting?**

- Verify `VITE_WS_URL` configuration
- Check browser dev tools Network tab
- Ensure firewall allows WebSocket connections

**Docker build failing?**

```bash
# Clean build
docker-compose down -v
docker system prune -a
docker-compose build --no-cache
docker-compose up -d
```

### File Structure

```
SOC-Automation/
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── pages/           # Page components
│   │   ├── components/      # Reusable components
│   │   ├── lib/            # API & utilities
│   │   └── store/          # State management
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── app/                     # Python backend
├── docker-compose.yml       # Full stack orchestration
└── README.md
```

### Key Technologies

**Frontend:**

- React 18, TypeScript, Vite
- Tailwind CSS, Chart.js
- React Router, TanStack Query
- Socket.IO Client

**Backend:**

- FastAPI, Python 3.11
- PostgreSQL, Redis, Elasticsearch
- Celery, Socket.IO

### Next Steps

1. ✅ Explore the dashboard
2. ✅ Create some test alerts
3. ✅ Try IOC enrichment
4. ✅ Execute a playbook
5. ✅ Customize the UI theme

### Documentation

- [Frontend README](frontend/README.md) - Detailed UI documentation
- [API Documentation](docs/API.md) - API reference
- [Deployment Guide](docs/DEPLOYMENT.md) - Production deployment
- [Contributing](CONTRIBUTING.md) - Development guidelines

### Support

- GitHub Issues: Report bugs
- Documentation: Check docs/ directory
- API Docs: http://localhost:8000/api/docs

---

**Happy SOC Automation! 🚀**
