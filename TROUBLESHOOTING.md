# 🔧 Troubleshooting Guide

This guide helps you resolve common issues with the SOC Automation Platform.

## 🚨 Common Issues

### 1. Import Errors in VS Code (Python)

**Symptoms:**

```
Import "fastapi" could not be resolved
Import "sqlalchemy" could not be resolved
Import "pydantic_settings" could not be resolved
```

**Solution:**

#### Option A: Install Dependencies Globally

```bash
python3 -m pip install -r requirements.txt
```

#### Option B: Use Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# or
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Select Python interpreter in VS Code:
# 1. Press Cmd+Shift+P (macOS) or Ctrl+Shift+P (Windows/Linux)
# 2. Type "Python: Select Interpreter"
# 3. Choose the venv interpreter (./venv/bin/python)
```

#### Option C: Run Setup Script

```bash
chmod +x setup-dev.sh
./setup-dev.sh
```

---

### 2. TypeScript/React Errors in Frontend

**Symptoms:**

```
Cannot find module 'axios' or its corresponding type declarations.
Cannot find module 'react' or its corresponding type declarations.
Property 'env' does not exist on type 'ImportMeta'.
```

**Solution:**

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# If that doesn't work, try:
rm -rf node_modules package-lock.json
npm install

# Start dev server to verify
npm run dev
```

---

### 3. Tailwind CSS Linting Errors

**Symptoms:**

```
Unknown at rule @tailwind
Unknown at rule @apply
```

**Solution:**

These are false positives. Tailwind directives are valid. To fix:

1. **Install VS Code Extension:**

   - Install "Tailwind CSS IntelliSense" extension
   - Reload VS Code

2. **Add to VS Code settings.json:**

```json
{
  "css.lint.unknownAtRules": "ignore",
  "scss.lint.unknownAtRules": "ignore"
}
```

3. **Or disable CSS validation:**

```json
{
  "css.validate": false
}
```

---

### 4. Docker Container Vulnerabilities

**Symptoms:**

```
The image contains 2 high vulnerabilities
```

**Solution:**

This is a Docker security scanner warning. To fix:

1. **Update base image in Dockerfile:**

```dockerfile
# Instead of:
FROM node:20-alpine AS builder

# Use:
FROM node:20-alpine3.19 AS builder
```

2. **Or ignore if acceptable for development:**
   - These are typically minor vulnerabilities
   - Production should use latest security patches

---

### 5. wazuh-api Package Not Found

**Symptoms:**

```
ERROR: No matching distribution found for wazuh-api==0.1.0
```

**Solution:**

✅ **Already Fixed!** The requirements.txt has been updated to remove the non-existent `wazuh-api` package. The Wazuh integration uses the REST API directly via `requests`.

If you still see this error:

```bash
# Pull latest changes or manually edit requirements.txt
# Remove the line: wazuh-api==0.1.0
```

---

### 6. Port Already in Use

**Symptoms:**

```
Error: Port 8000 is already in use
Error: Port 3000 is already in use
```

**Solution:**

#### Option A: Kill the process

```bash
# Find process on port 8000
lsof -ti:8000 | xargs kill -9

# Find process on port 3000
lsof -ti:3000 | xargs kill -9
```

#### Option B: Use different ports

```bash
# Backend
uvicorn app.main:app --reload --port 8001

# Frontend
cd frontend
npm run dev -- --port 3001
```

---

### 7. Database Connection Error

**Symptoms:**

```
sqlalchemy.exc.OperationalError: could not connect to server
Connection refused
```

**Solution:**

#### If using Docker:

```bash
# Start PostgreSQL
docker-compose up -d postgres

# Check if running
docker ps | grep postgres
```

#### If using local PostgreSQL:

```bash
# Check if PostgreSQL is running
brew services list  # macOS
sudo systemctl status postgresql  # Linux

# Start PostgreSQL
brew services start postgresql  # macOS
sudo systemctl start postgresql  # Linux
```

#### Update .env with correct credentials:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/soc_automation
```

---

### 8. Redis Connection Error

**Symptoms:**

```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Solution:**

#### If using Docker:

```bash
# Start Redis
docker-compose up -d redis

# Check if running
docker ps | grep redis
```

#### If using local Redis:

```bash
# Install Redis (if not installed)
brew install redis  # macOS
sudo apt-get install redis  # Ubuntu

# Start Redis
brew services start redis  # macOS
sudo systemctl start redis  # Linux

# Test connection
redis-cli ping  # Should return PONG
```

---

### 9. Elasticsearch Connection Error

**Symptoms:**

```
elasticsearch.exceptions.ConnectionError
```

**Solution:**

#### If using Docker:

```bash
# Start Elasticsearch
docker-compose up -d elasticsearch

# Wait 30 seconds for startup
sleep 30

# Check if running
curl http://localhost:9200
```

#### Update memory limits (if fails to start):

```yaml
# In docker-compose.yml, add:
elasticsearch:
  environment:
    - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
```

---

### 10. Celery Worker Not Processing Tasks

**Symptoms:**

- Tasks stuck in pending
- No logs from worker

**Solution:**

```bash
# Start Celery worker with verbose logging
celery -A app.tasks worker --loglevel=debug

# Check Redis connection (Celery uses Redis)
redis-cli ping

# Restart all Celery services
docker-compose restart worker beat
```

---

### 11. Frontend Build Errors

**Symptoms:**

```
Error: Build failed
Module not found
```

**Solution:**

```bash
cd frontend

# Clear cache and reinstall
rm -rf node_modules .vite dist package-lock.json
npm install

# Try building
npm run build

# If still fails, check Node version
node --version  # Should be 18 or higher

# Update Node if needed (using nvm)
nvm install 20
nvm use 20
```

---

### 12. API Returns 401 Unauthorized

**Symptoms:**

- Login fails
- API calls return 401

**Solution:**

1. **Check credentials:**

   - Default: `admin` / `Admin@123456`

2. **Clear browser cache and tokens:**

   ```javascript
   // In browser console
   localStorage.clear();
   sessionStorage.clear();
   ```

3. **Check JWT secret in .env:**

   ```env
   SECRET_KEY=your-secret-key-here
   ```

4. **Verify token expiration:**
   - Default: 30 minutes
   - Update in `app/config.py` if needed

---

### 13. CORS Errors in Browser

**Symptoms:**

```
Access to XMLHttpRequest blocked by CORS policy
```

**Solution:**

1. **Check frontend .env:**

   ```env
   VITE_API_URL=http://localhost:8000
   ```

2. **Check backend CORS settings in `app/main.py`:**

   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://localhost:3000"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

3. **Restart both frontend and backend**

---

### 14. Charts Not Displaying

**Symptoms:**

- Dashboard shows empty charts
- Console errors about Chart.js

**Solution:**

```bash
cd frontend

# Reinstall chart dependencies
npm install chart.js react-chartjs-2 --force

# Clear browser cache
# Then refresh page
```

---

### 15. WebSocket Connection Failed

**Symptoms:**

```
WebSocket connection to 'ws://localhost:8000' failed
```

**Solution:**

1. **Check backend is running:**

   ```bash
   curl http://localhost:8000/health
   ```

2. **Check WebSocket URL in frontend:**

   ```env
   # frontend/.env
   VITE_WS_URL=ws://localhost:8000
   ```

3. **Restart both services**

---

## 🛠️ Quick Fixes

### Reset Everything

```bash
# Stop all services
docker-compose down -v

# Clean Python cache
find . -type d -name "__pycache__" -exec rm -r {} +
find . -type f -name "*.pyc" -delete

# Clean frontend
cd frontend
rm -rf node_modules .vite dist
cd ..

# Reinstall everything
./setup-dev.sh

# Start fresh
docker-compose up -d
```

### Check All Services Status

```bash
# Docker services
docker-compose ps

# Backend
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000

# PostgreSQL
docker exec -it soc-postgres pg_isready

# Redis
docker exec -it soc-redis redis-cli ping

# Elasticsearch
curl http://localhost:9200
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f frontend
docker-compose logs -f worker

# Backend logs
tail -f logs/app.log

# Frontend dev server (if running locally)
cd frontend && npm run dev
```

---

## 📊 VS Code Issues

### Python Extension Not Working

1. **Install Python extension:**

   - Search for "Python" by Microsoft
   - Install and reload

2. **Select interpreter:**

   - `Cmd+Shift+P` → "Python: Select Interpreter"
   - Choose `./venv/bin/python`

3. **Reload VS Code:**
   - `Cmd+Shift+P` → "Developer: Reload Window"

### ESLint/TypeScript Issues

1. **Install extensions:**

   - ESLint
   - TypeScript and JavaScript Language Features

2. **Reload VS Code after npm install:**
   ```bash
   cd frontend && npm install
   # Then reload VS Code
   ```

### Multiple Workspace Folders

If errors persist, try:

```bash
# Close VS Code
# Open only the SOC-Automation folder
code /Users/amiths/SOC-Automation
```

---

## 🔍 Diagnostic Commands

```bash
# Check Python environment
which python3
python3 --version
pip list

# Check Node environment
which node
node --version
npm --version

# Check Docker
docker --version
docker-compose --version
docker ps

# Check network
curl -I http://localhost:8000/health
curl -I http://localhost:3000

# Check ports in use
lsof -i :8000
lsof -i :3000
lsof -i :5432
lsof -i :6379
lsof -i :9200

# Check disk space
df -h

# Check memory
free -h  # Linux
vm_stat  # macOS
```

---

## 💡 Best Practices

1. **Always use virtual environment for Python**
2. **Run `npm install` in frontend before starting dev server**
3. **Use Docker Compose for development (easiest)**
4. **Check logs when something fails**
5. **Clear browser cache when frontend acts weird**
6. **Restart services after .env changes**
7. **Keep Node and Python updated**
8. **Don't commit `.env` files**

---

## 🆘 Still Having Issues?

1. **Check existing issues on GitHub**
2. **Run the setup script:** `./setup-dev.sh`
3. **Try the reset procedure above**
4. **Check all prerequisites are installed**
5. **Verify all services are running**
6. **Review logs for specific error messages**

---

## 📚 Additional Resources

- [GETTING_STARTED.md](GETTING_STARTED.md) - Setup guide
- [README.md](README.md) - Project overview
- [frontend/README.md](frontend/README.md) - Frontend docs
- [docs/API.md](docs/API.md) - API documentation
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Deployment guide

---

**Note:** Most errors are due to missing dependencies. Running `./setup-dev.sh` fixes 90% of issues!
