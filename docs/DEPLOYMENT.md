# Deployment Guide

## Table of Contents

- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Railway Deployment](#railway-deployment)
- [AWS Deployment](#aws-deployment)
- [Azure Deployment](#azure-deployment)
- [Production Considerations](#production-considerations)

## Local Development

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Git

### Setup Steps

1. **Clone and Setup Environment**

```bash
git clone https://github.com/AmithhSandesh/SOC-Automation.git
cd SOC-Automation
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure Environment**

```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Setup Database**

```bash
# Create database
createdb soc_automation

# Run migrations (if using Alembic)
alembic upgrade head

# Or initialize directly
python -c "from app.database import init_db; init_db()"
```

4. **Start Services**

```bash
# Terminal 1: API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Celery Worker
celery -A app.tasks.celery_app worker --loglevel=info

# Terminal 3: Celery Beat
celery -A app.tasks.celery_app beat --loglevel=info
```

5. **Access Application**

- API: http://localhost:8000
- Docs: http://localhost:8000/api/docs
- Metrics: http://localhost:9090/metrics

---

## Docker Deployment

### Prerequisites

- Docker 24+
- Docker Compose 2.0+

### Quick Start

```bash
# Clone repository
git clone https://github.com/AmithhSandesh/SOC-Automation.git
cd SOC-Automation

# Configure environment
cp .env.example .env
# Edit .env with your configuration

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Initialize database
docker-compose exec api python -c "from app.database import init_db; init_db()"

# Create admin user
docker-compose exec api python scripts/create_admin.py
```

### Service URLs

- API: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Elasticsearch: http://localhost:9200

### Managing Services

```bash
# Stop services
docker-compose stop

# Restart services
docker-compose restart

# View service status
docker-compose ps

# Scale workers
docker-compose up -d --scale worker=3

# Remove all containers
docker-compose down

# Remove with volumes (WARNING: deletes data)
docker-compose down -v
```

### Production Docker Setup

Create `docker-compose.prod.yml`:

```yaml
version: "3.8"

services:
  api:
    build: .
    environment:
      - ENVIRONMENT=production
      - DEBUG=False
    restart: always
    deploy:
      replicas: 2
      resources:
        limits:
          cpus: "2"
          memory: 2G

  worker:
    build: .
    command: celery -A app.tasks.celery_app worker --concurrency=4
    restart: always
    deploy:
      replicas: 3
```

Deploy:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

## Railway Deployment

### Prerequisites

- Railway account
- Railway CLI

### Setup

1. **Install Railway CLI**

```bash
npm install -g @railway/cli
```

2. **Login**

```bash
railway login
```

3. **Initialize Project**

```bash
cd SOC-Automation
railway init
```

4. **Add Services**

```bash
# Add PostgreSQL
railway add postgresql

# Add Redis
railway add redis
```

5. **Configure Environment Variables**

```bash
# Set variables
railway variables set SECRET_KEY=your-secret-key
railway variables set JWT_SECRET_KEY=your-jwt-secret
railway variables set WAZUH_API_URL=https://your-wazuh
railway variables set MISP_URL=https://your-misp
railway variables set VIRUSTOTAL_API_KEY=your-key
railway variables set OTX_API_KEY=your-key
railway variables set THEHIVE_URL=http://your-thehive

# View variables
railway variables
```

6. **Deploy**

```bash
railway up
```

7. **View Logs**

```bash
railway logs
```

8. **Get Domain**

```bash
railway domain
```

### Railway Configuration Files

**railway.json**:

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Dockerfile"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

**Procfile**:

```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
worker: celery -A app.tasks.celery_app worker --loglevel=info
beat: celery -A app.tasks.celery_app beat --loglevel=info
```

---

## AWS Deployment

### Architecture

```
ALB → ECS Fargate → RDS PostgreSQL
                 → ElastiCache Redis
                 → CloudWatch Logs
```

### Prerequisites

- AWS Account
- AWS CLI configured
- Terraform (optional)

### ECS Deployment

1. **Create ECR Repository**

```bash
aws ecr create-repository --repository-name soc-automation
```

2. **Build and Push Image**

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -t soc-automation .

# Tag image
docker tag soc-automation:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/soc-automation:latest

# Push image
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/soc-automation:latest
```

3. **Create RDS Database**

```bash
aws rds create-db-instance \
  --db-instance-identifier soc-automation-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --master-username admin \
  --master-user-password YourPassword123! \
  --allocated-storage 20
```

4. **Create ElastiCache Redis**

```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id soc-automation-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

5. **Create ECS Task Definition**

See `aws/ecs-task-definition.json`

6. **Create ECS Service**

```bash
aws ecs create-service \
  --cluster soc-automation \
  --service-name soc-api \
  --task-definition soc-automation:1 \
  --desired-count 2 \
  --launch-type FARGATE
```

---

## Azure Deployment

### Architecture

```
Azure App Service → Azure Database for PostgreSQL
                 → Azure Cache for Redis
                 → Application Insights
```

### Prerequisites

- Azure Account
- Azure CLI

### Deployment Steps

1. **Login to Azure**

```bash
az login
```

2. **Create Resource Group**

```bash
az group create --name soc-automation-rg --location eastus
```

3. **Create PostgreSQL Database**

```bash
az postgres flexible-server create \
  --resource-group soc-automation-rg \
  --name soc-automation-db \
  --location eastus \
  --admin-user socadmin \
  --admin-password YourPassword123! \
  --sku-name Standard_B1ms \
  --version 15
```

4. **Create Redis Cache**

```bash
az redis create \
  --resource-group soc-automation-rg \
  --name soc-automation-redis \
  --location eastus \
  --sku Basic \
  --vm-size c0
```

5. **Create App Service**

```bash
az appservice plan create \
  --name soc-automation-plan \
  --resource-group soc-automation-rg \
  --is-linux \
  --sku B1

az webapp create \
  --resource-group soc-automation-rg \
  --plan soc-automation-plan \
  --name soc-automation-api \
  --deployment-container-image-name <your-registry>/soc-automation:latest
```

6. **Configure App Settings**

```bash
az webapp config appsettings set \
  --resource-group soc-automation-rg \
  --name soc-automation-api \
  --settings \
    DATABASE_URL="postgresql://..." \
    REDIS_URL="redis://..." \
    SECRET_KEY="your-secret"
```

---

## Production Considerations

### Security

1. **Environment Variables**

   - Never commit sensitive data
   - Use secrets management (AWS Secrets Manager, Azure Key Vault)
   - Rotate keys regularly

2. **SSL/TLS**

   - Enable HTTPS only
   - Use valid certificates
   - Configure HSTS headers

3. **Network Security**

   - Use VPC/VNet
   - Configure security groups
   - Enable firewall rules
   - Use private subnets for databases

4. **Authentication**
   - Strong password policies
   - Multi-factor authentication
   - Regular token rotation
   - IP whitelisting

### Performance

1. **Scaling**

   - Horizontal scaling for API
   - Multiple Celery workers
   - Database read replicas
   - Redis cluster

2. **Caching**

   - Redis for session storage
   - Cache frequent queries
   - CDN for static assets

3. **Database**

   - Connection pooling
   - Query optimization
   - Regular VACUUM
   - Proper indexing

4. **Monitoring**
   - Prometheus metrics
   - Application logs
   - Error tracking (Sentry)
   - Performance monitoring (APM)

### Backup & Recovery

1. **Database Backups**

```bash
# PostgreSQL backup
pg_dump -h localhost -U user soc_automation > backup.sql

# Automated backups
0 2 * * * pg_dump -h localhost -U user soc_automation > /backups/soc_$(date +\%Y\%m\%d).sql
```

2. **Application Backups**

   - Git repository
   - Configuration files
   - ML models
   - Playbooks

3. **Disaster Recovery**
   - Multi-region deployment
   - Regular DR drills
   - Documented procedures

### High Availability

1. **Load Balancing**

   - Multiple API instances
   - Health checks
   - Session affinity

2. **Database HA**

   - Primary-replica setup
   - Automatic failover
   - Connection pooling

3. **Redis HA**
   - Redis Sentinel
   - Redis Cluster
   - Automatic failover

### Logging & Monitoring

1. **Structured Logging**

   - JSON format
   - Correlation IDs
   - Log aggregation (ELK, Splunk)

2. **Metrics**

   - Prometheus metrics
   - Grafana dashboards
   - Alerting rules

3. **Health Checks**

```python
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "database": check_db(),
        "redis": check_redis(),
        "elasticsearch": check_es()
    }
```

### Maintenance

1. **Updates**

   - Regular dependency updates
   - Security patches
   - Database migrations

2. **Monitoring**

   - Resource usage
   - Error rates
   - Response times
   - Queue lengths

3. **Testing**
   - Automated tests
   - Integration tests
   - Load testing
   - Security scanning

---

## Troubleshooting

### Common Issues

1. **Database Connection Failed**

```bash
# Check connection
psql -h localhost -U user -d soc_automation

# Check DATABASE_URL format
postgresql://user:password@host:5432/database
```

2. **Redis Connection Failed**

```bash
# Test Redis
redis-cli -h localhost ping

# Check REDIS_URL format
redis://localhost:6379/0
```

3. **Celery Not Processing Tasks**

```bash
# Check worker status
celery -A app.tasks.celery_app inspect active

# Purge queue
celery -A app.tasks.celery_app purge
```

4. **API Not Responding**

```bash
# Check logs
docker-compose logs api

# Check process
ps aux | grep uvicorn

# Check port
netstat -tulpn | grep 8000
```

---

## Support

For deployment issues:

- GitHub Issues: https://github.com/AmithhSandesh/SOC-Automation/issues
- Documentation: https://github.com/AmithhSandesh/SOC-Automation/docs
