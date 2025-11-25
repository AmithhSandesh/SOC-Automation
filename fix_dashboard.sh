#!/bin/bash

# Fix Dashboard - Complete diagnostic and repair script
echo "=================================="
echo "🔧 SOC DASHBOARD FIX SCRIPT"
echo "=================================="
echo ""

# Set Docker path
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"

# Check if Docker is running
if ! docker ps > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "   Please start Docker Desktop and try again"
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Check containers
echo "📦 Checking containers..."
docker ps --format "table {{.Names}}\t{{.Status}}" | grep soc

echo ""
echo "🔍 Step 1: Checking database..."
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import Alert, ThreatIntel, User
db = SessionLocal()
alert_count = db.query(Alert).count()
threat_count = db.query(ThreatIntel).count()
user_count = db.query(User).count()
print(f'Users: {user_count}')
print(f'Alerts: {alert_count}')
print(f'Threat Intel: {threat_count}')
db.close()
" 2>/dev/null || echo "❌ Database check failed"

echo ""
echo "🔍 Step 2: Testing API keys..."
docker exec soc-automation-api python scripts/test_apis.py 2>/dev/null || echo "⚠️  API test had issues"

echo ""
echo "🔍 Step 3: Checking if alerts exist..."
ALERT_COUNT=$(docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import Alert
db = SessionLocal()
count = db.query(Alert).count()
print(count)
db.close()
" 2>/dev/null)

echo "Found $ALERT_COUNT alerts in database"

if [ "$ALERT_COUNT" == "0" ] || [ -z "$ALERT_COUNT" ]; then
    echo ""
    echo "⚠️  No alerts found! Generating sample data..."
    echo ""
    
    # Generate alerts
    echo "📊 Generating 100 realistic security alerts..."
    docker exec soc-automation-api python scripts/generate_realistic_data.py --count 100 --hours 24
    
    echo ""
    echo "🛡️  Importing threat intelligence..."
    docker exec soc-automation-api python scripts/import_threat_intel.py
    
    echo ""
    echo "✅ Data generation complete!"
else
    echo "✅ Database has alerts already"
fi

echo ""
echo "🔍 Step 4: Verifying API endpoint..."
# Get a fresh token
echo "Getting authentication token..."
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin@123456" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo "❌ Failed to get authentication token"
    echo "   Checking if admin user exists..."
    docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash
db = SessionLocal()
admin = db.query(User).filter(User.username == 'admin').first()
if not admin:
    print('Creating admin user...')
    admin = User(
        username='admin',
        email='admin@soc.local',
        hashed_password=get_password_hash('Admin@123456'),
        is_active=True,
        is_admin=True
    )
    db.add(admin)
    db.commit()
    print('✅ Admin user created: admin / Admin@123456')
else:
    print('✅ Admin user exists')
db.close()
"
    echo ""
    echo "Try logging in again with: admin / Admin@123456"
else
    echo "✅ Authentication working"
    echo ""
    echo "Testing /api/alerts endpoint..."
    ALERTS_RESPONSE=$(curl -s "http://localhost:8000/api/alerts?limit=5" \
      -H "Authorization: Bearer $TOKEN")
    
    echo "$ALERTS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$ALERTS_RESPONSE"
fi

echo ""
echo "🔍 Step 5: Checking frontend configuration..."
if [ -f "frontend/.env" ]; then
    echo "✅ Frontend .env exists"
    cat frontend/.env | grep VITE_API_URL || echo "VITE_API_URL not set"
else
    echo "⚠️  Creating frontend .env..."
    echo "VITE_API_URL=http://localhost:8000" > frontend/.env
    echo "✅ Created frontend/.env"
fi

echo ""
echo "=================================="
echo "🎯 FINAL STATUS"
echo "=================================="
echo ""

# Get final counts
docker exec soc-automation-api python scripts/quick_check.py 2>/dev/null

echo ""
echo "🌐 Access your platform:"
echo "   Frontend: http://localhost:3000"
echo "   API Docs: http://localhost:8000/api/docs"
echo "   Login: admin / Admin@123456"
echo ""
echo "🔄 If dashboard still shows no data:"
echo "   1. Open browser DevTools (F12)"
echo "   2. Go to Network tab"
echo "   3. Refresh the dashboard"
echo "   4. Look for /api/alerts request"
echo "   5. Check if it returns 200 with data"
echo ""
echo "=================================="
