# 🎨 SOC Automation Platform - Visual Guide

## 🏠 Your Complete System

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                   │
│                    🌐 WEB INTERFACE (NEW!)                        │
│                    http://localhost:3000                         │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                                                            │   │
│  │  📊 Dashboard      🔔 Alerts       🛡️ Threat Intel       │   │
│  │  🤖 Playbooks      ⚡ Correlation   🧠 Machine Learning    │   │
│  │  💼 Cases          ⚙️ Settings                            │   │
│  │                                                            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└───────────────────────────┬───────────────────────────────────────┘
                            │
                    REST API + WebSocket
                            │
┌───────────────────────────▼───────────────────────────────────────┐
│                                                                   │
│                    📚 API BACKEND                                 │
│                    http://localhost:8000                         │
│                                                                   │
│  ┌────────────────────────────────────────────────────────┐     │
│  │  Authentication  │  SIEM Integration │  Threat Intel   │     │
│  │  Playbook Engine │  ML Models       │  Correlation    │     │
│  │  Case Management │  Real-time Alerts │  Async Tasks   │     │
│  └────────────────────────────────────────────────────────┘     │
│                                                                   │
└───────────┬─────────────┬──────────────┬─────────────────────────┘
            │             │              │
    ┌───────▼──────┐  ┌──▼─────┐  ┌────▼─────────┐
    │ PostgreSQL   │  │ Redis  │  │ Elasticsearch │
    │   Database   │  │ Cache  │  │     SIEM      │
    └──────────────┘  └────────┘  └───────────────┘
```

## 📱 Available Interfaces

### 1. Web Dashboard (Primary Interface)

```
🌐 URL: http://localhost:3000
👤 Login: admin / Admin@123456

Features:
├─ 📊 Real-time Dashboard
│  ├─ Alert statistics (Total, Critical, Active, Response Time)
│  ├─ 7-day trend chart
│  ├─ Severity distribution pie chart
│  └─ Recent alerts table
│
├─ 🔔 Alert Management
│  ├─ Search and filter alerts
│  ├─ View alert details
│  ├─ Update alert status
│  ├─ Enrich with threat intelligence
│  └─ Execute playbooks
│
├─ 🛡️ Threat Intelligence
│  ├─ Enrich IOCs (IP, Domain, URL, Hash)
│  ├─ Multi-source results (VirusTotal, MISP, OTX)
│  ├─ Verdict with confidence score
│  └─ Detailed threat analysis
│
└─ 🤖 Playbook Execution
   ├─ Select from pre-built playbooks
   ├─ Custom JSON context
   ├─ Real-time execution status
   └─ Execution history
```

### 2. API Documentation (Interactive)

```
📚 URL: http://localhost:8000/api/docs

Explore 40+ API endpoints:
├─ /api/auth/*          - Authentication
├─ /api/siem/*          - SIEM operations
├─ /api/threat-intel/*  - IOC enrichment
├─ /api/playbooks/*     - Playbook execution
├─ /api/ml/*            - Machine learning
├─ /api/correlation/*   - Event correlation
├─ /api/alerts/*        - Alert management
└─ /api/cases/*         - Case management
```

### 3. Health Monitoring

```
❤️ URL: http://localhost:8000/health
📊 Metrics: http://localhost:9090/metrics
```

## 🎯 Quick Actions

### Login & Explore

```
1. Open http://localhost:3000
2. Login: admin / Admin@123456
3. View real-time dashboard
4. Click through different sections
```

### Manage Alerts

```
1. Navigate to "Alerts"
2. Use filters (Severity, Status)
3. Click an alert for details
4. Update status or enrich
```

### Enrich IOC

```
1. Go to "Threat Intel"
2. Enter IP: 8.8.8.8
3. Select: IP Address
4. Click "Enrich IOC"
5. View multi-source results
```

### Execute Playbook

```
1. Navigate to "Playbooks"
2. Select "Malware Response"
3. Modify JSON context (optional)
4. Click "Execute Playbook"
5. Watch status updates
```

## 🎨 Color Scheme

### Severity Colors

```
🔴 Critical  - Red (danger-600)
🟠 High      - Orange (warning-600)
🟡 Medium    - Yellow (yellow-600)
🟢 Low       - Green (success-600)
```

### Status Colors

```
🔵 Open          - Blue (primary-600)
🟠 Investigating - Orange (warning-600)
🟢 Resolved      - Green (success-600)
⚪ False Positive - Gray (gray-600)
```

## 📊 Dashboard Widgets

```
┌────────────────────┬────────────────────┬────────────────────┬────────────────────┐
│  📊 Total Alerts   │  🔴 Critical       │  ⚡ Active          │  ⏱️ Avg Response   │
│      1,234         │      56            │      89            │      2.3m          │
│  ↗️ +12% from week │  ↘️ -5% from week  │  ↗️ +8% from week  │  ↘️ -15% from week │
└────────────────────┴────────────────────┴────────────────────┴────────────────────┘

┌──────────────────────────────────────────┐ ┌──────────────────────────────────────┐
│         📈 Alert Trends (7 Days)         │ │    🥧 Alerts by Severity             │
│                                          │ │                                      │
│  80─                      ●              │ │         🔴 Critical: 56              │
│  60─          ●                          │ │         🟠 High: 234                 │
│  40─  ●                                  │ │         🟡 Medium: 567               │
│  20─                                     │ │         🟢 Low: 377                  │
│   0─────────────────────────────────────│ │                                      │
│     Mon Tue Wed Thu Fri Sat Sun          │ │                                      │
└──────────────────────────────────────────┘ └──────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────────┐
│                           📋 Recent Alerts                                        │
├──────────────┬────────────────────────────┬──────────┬────────────┬─────────────┤
│ Severity     │ Description                 │ Source   │ Status     │ Time        │
├──────────────┼────────────────────────────┼──────────┼────────────┼─────────────┤
│ 🔴 Critical  │ Malware detected on host    │ Wazuh    │ 🔵 Open    │ 2 mins ago  │
│ 🟠 High      │ Brute force attempt         │ SIEM     │ 🟠 Investigating │ 5 mins ago  │
│ 🟡 Medium    │ Suspicious network activity │ SIEM     │ 🔵 Open    │ 10 mins ago │
└──────────────┴────────────────────────────┴──────────┴────────────┴─────────────┘
```

## 🗺️ Navigation

### Sidebar Menu

```
╔═══════════════════════════╗
║  🛡️ SOC Platform          ║
╠═══════════════════════════╣
║  🏠 Dashboard             ║  ← Active: highlighted in blue
║  🔔 Alerts                ║
║  🛡️ Threat Intel          ║
║  🤖 Playbooks             ║
║  ⚡ Correlation           ║
║  🧠 Machine Learning      ║
║  💼 Cases                 ║
║  ⚙️ Settings              ║
╠═══════════════════════════╣
║  👤 admin                 ║
║  📧 admin@example.com     ║
║  🚪 Logout                ║
╚═══════════════════════════╝
```

## 📱 Responsive Design

### Desktop (1920x1080)

```
┌────────────────────────────────────────────────────────────┐
│  [Sidebar]  [Header: Dashboard                    🟢 Online]│
│     │       ┌──────────────────────────────────────────────┐│
│     │       │  [Stat Cards: 4 columns]                     ││
│     │       ├──────────────────────────────────────────────┤│
│     │       │  [Charts: 2 columns]                         ││
│     │       ├──────────────────────────────────────────────┤│
│     │       │  [Recent Alerts Table]                       ││
│     │       └──────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────┘
```

### Tablet (768x1024)

```
┌────────────────────────────────────┐
│  [Collapsed] [Dashboard   🟢 Online]│
│     [☰]      ┌────────────────────┐│
│              │  [Stats: 2 cols]   ││
│              ├────────────────────┤│
│              │  [Charts stacked]  ││
│              ├────────────────────┤│
│              │  [Alerts table]    ││
│              └────────────────────┘│
└────────────────────────────────────┘
```

### Mobile (375x667)

```
┌──────────────────┐
│ [☰] Dashboard ▼  │
├──────────────────┤
│  [Stats stack]   │
│  [Charts stack]  │
│  [Alerts list]   │
└──────────────────┘
```

## 🔐 Security Features

```
🔒 Authentication
├─ JWT token-based auth
├─ Secure password hashing
├─ Token expiration
└─ Auto-refresh tokens

🛡️ Security Headers
├─ X-Frame-Options: SAMEORIGIN
├─ X-XSS-Protection: 1; mode=block
├─ X-Content-Type-Options: nosniff
└─ Referrer-Policy: no-referrer-when-downgrade

🔐 HTTPS Ready
└─ SSL/TLS configuration available
```

## 📊 Data Flow

```
User Action (UI)
    ↓
React Component
    ↓
API Client (axios)
    ↓
FastAPI Backend
    ↓
Database/Services
    ↓
Response
    ↓
React Query Cache
    ↓
UI Update

WebSocket Flow:
Backend Event → Socket.IO → Frontend Listener → UI Update
```

## 🎁 What You Get

✅ **Modern UI** - React 18 + TypeScript + Tailwind CSS
✅ **10 Pages** - Dashboard, Alerts, Threat Intel, Playbooks, and more
✅ **Real-time** - WebSocket updates for live data
✅ **Responsive** - Works on all devices
✅ **Secure** - JWT authentication + security headers
✅ **Fast** - Optimized build, code splitting, caching
✅ **Documented** - Complete setup and user guides
✅ **Production Ready** - Docker + Nginx deployment

## 🚀 Getting Started

```bash
# 1. Start everything
docker-compose up -d

# 2. Wait 30 seconds for services to start

# 3. Open browser
open http://localhost:3000

# 4. Login
Username: admin
Password: Admin@123456

# 5. Explore!
```

## 📚 Documentation

- [Main README](README.md) - Complete system documentation
- [Frontend README](frontend/README.md) - UI-specific docs
- [Getting Started](GETTING_STARTED.md) - Detailed walkthrough
- [Frontend Setup](FRONTEND_SETUP.md) - Frontend guide
- [Quick Reference](QUICKSTART.md) - Command reference
- [API Docs](http://localhost:8000/api/docs) - Interactive API

---

**Your SOC Automation Platform is Ready! 🎉**

Explore, customize, and enjoy your complete security automation system!
