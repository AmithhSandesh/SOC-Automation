# SOC Automation Frontend

Modern React-based web interface for the SOC Automation Platform.

## Features

- 🎨 **Modern UI**: Built with React 18 + TypeScript + Tailwind CSS
- 📊 **Real-time Dashboard**: Live metrics, charts, and alert monitoring
- 🔔 **Alert Management**: Filter, search, and manage security alerts
- 🛡️ **Threat Intelligence**: IOC enrichment with VirusTotal, MISP, and OTX
- 🤖 **Playbook Execution**: Execute SOAR playbooks with custom context
- 🔄 **Real-time Updates**: WebSocket connection for live alert updates
- 📱 **Responsive Design**: Works on desktop, tablet, and mobile devices
- 🔐 **Authentication**: JWT-based authentication with secure token management

## Tech Stack

- **React 18**: Modern React with hooks and functional components
- **TypeScript**: Type-safe development
- **Vite**: Fast build tool and dev server
- **React Router**: Client-side routing
- **TanStack Query**: Data fetching and caching
- **Tailwind CSS**: Utility-first CSS framework
- **Chart.js**: Data visualization
- **Socket.IO**: Real-time WebSocket communication
- **Zustand**: Lightweight state management

## Prerequisites

- Node.js 18+ and npm
- Backend API running on port 8000

## Installation

### Development Setup

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Create environment file:

```bash
cp .env.example .env
```

3. Configure API URL in `.env`:

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

4. Start development server:

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Production Build

1. Build the application:

```bash
npm run build
```

2. Preview production build:

```bash
npm run preview
```

### Docker Deployment

1. Build Docker image:

```bash
docker build -t soc-automation-ui .
```

2. Run container:

```bash
docker run -p 80:80 soc-automation-ui
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   └── Layout.tsx       # Main layout with sidebar
│   ├── lib/                 # Utilities and services
│   │   ├── api.ts          # API client and endpoints
│   │   ├── utils.ts        # Helper functions
│   │   └── websocket.ts    # WebSocket service
│   ├── pages/              # Page components
│   │   ├── Dashboard.tsx   # Main dashboard
│   │   ├── Alerts.tsx      # Alert list
│   │   ├── AlertDetail.tsx # Alert details
│   │   ├── ThreatIntelligence.tsx
│   │   ├── Playbooks.tsx
│   │   ├── Correlation.tsx
│   │   ├── MachineLearning.tsx
│   │   ├── Cases.tsx
│   │   ├── Settings.tsx
│   │   ├── Login.tsx
│   │   └── Register.tsx
│   ├── store/              # State management
│   │   └── authStore.ts    # Authentication state
│   ├── App.tsx             # Root component
│   ├── main.tsx           # Entry point
│   └── index.css          # Global styles
├── public/                 # Static assets
├── Dockerfile             # Docker configuration
├── nginx.conf            # Nginx configuration
├── vite.config.ts        # Vite configuration
├── tailwind.config.js    # Tailwind CSS configuration
└── package.json          # Dependencies
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Features Guide

### Dashboard

- Real-time alert statistics
- Alert trends chart
- Severity distribution chart
- Recent alerts table
- System health indicators

### Alert Management

- Search and filter alerts by severity and status
- Export alerts to CSV
- View detailed alert information
- Update alert status
- Enrich alerts with threat intelligence
- Execute playbooks on alerts

### Threat Intelligence

- Enrich IOCs (IP, domain, URL, hash)
- View results from multiple sources:
  - VirusTotal
  - MISP
  - AlienVault OTX
- Overall verdict with confidence score

### Playbooks

- Select from predefined playbooks
- Execute with custom JSON context
- View recent execution history
- Monitor execution status

## Environment Variables

| Variable     | Description     | Default               |
| ------------ | --------------- | --------------------- |
| VITE_API_URL | Backend API URL | http://localhost:8000 |
| VITE_WS_URL  | WebSocket URL   | ws://localhost:8000   |

## API Integration

The frontend communicates with the backend API:

- **Authentication**: POST `/api/auth/login`, `/api/auth/register`
- **Alerts**: GET `/api/alerts`, `/api/siem/alerts`
- **Threat Intel**: POST `/api/threat-intel/enrich`
- **Playbooks**: POST `/api/playbooks/execute`
- **Cases**: GET `/api/cases`
- **ML**: POST `/api/ml/anomaly/detect`

See `src/lib/api.ts` for all available endpoints.

## Customization

### Theming

Colors are defined in `tailwind.config.js`:

```javascript
colors: {
  primary: { ... },
  danger: { ... },
  warning: { ... },
  success: { ... },
}
```

### Adding New Pages

1. Create component in `src/pages/`
2. Add route in `src/App.tsx`
3. Add navigation link in `src/components/Layout.tsx`

## Deployment

### With Docker Compose

The frontend is included in the main `docker-compose.yml`:

```yaml
frontend:
  build: ./frontend
  ports:
    - "3000:80"
  depends_on:
    - api
```

### With Nginx

1. Build the application:

```bash
npm run build
```

2. Copy `dist/` contents to web server:

```bash
cp -r dist/* /var/www/html/
```

3. Configure Nginx to proxy API requests (see `nginx.conf`)

### Environment-specific Builds

For different environments:

```bash
# Development
npm run dev

# Staging
VITE_API_URL=https://staging-api.example.com npm run build

# Production
VITE_API_URL=https://api.example.com npm run build
```

## Troubleshooting

### API Connection Issues

- Verify backend is running on port 8000
- Check CORS settings in backend
- Verify `VITE_API_URL` in `.env`

### WebSocket Not Connecting

- Ensure backend WebSocket is enabled
- Check `VITE_WS_URL` configuration
- Verify firewall allows WebSocket connections

### Build Errors

- Clear `node_modules` and reinstall: `rm -rf node_modules && npm install`
- Clear cache: `rm -rf dist && npm run build`

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Performance

- Code splitting with React lazy loading
- Optimized bundle size with tree shaking
- Gzip compression in production
- Static asset caching
- Efficient re-renders with React Query caching

## Security

- JWT token stored in localStorage
- Automatic token refresh
- Protected routes with authentication check
- HTTPS recommended for production
- Security headers configured in nginx
- XSS protection enabled

## Contributing

See main repository CONTRIBUTING.md

## License

MIT License - See LICENSE file

---

**Built with ❤️ for SOC automation research**
