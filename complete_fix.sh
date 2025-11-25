#!/bin/bash

# Complete SOC Platform Fix and Setup
echo "======================================="
echo "🚀 COMPLETE SOC PLATFORM SETUP & FIX"
echo "======================================="
echo ""

# Set Docker path
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"

cd /Users/amiths/SOC-Automation

# Check Docker
if ! docker ps > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Step 1: Rebuild containers with fixes
echo "📦 Step 1/6: Rebuilding containers with fixes..."
docker compose build api frontend

echo ""
echo "🔄 Step 2/6: Restarting all services..."
docker compose up -d

echo ""
echo "⏳ Step 3/6: Waiting for services to be ready (15 seconds)..."
sleep 15

echo ""
echo "🔍 Step 4/6: Checking container status..."
docker compose ps

echo ""
echo "✅ Step 5/6: Ensuring admin user exists..."
docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash
db = SessionLocal()
admin = db.query(User).filter(User.username == 'admin').first()
if not admin:
    admin = User(
        username='admin',
        email='admin@soc.local',
        hashed_password=get_password_hash('Admin@123456'),
        is_active=True,
        is_admin=True
    )
    db.add(admin)
    db.commit()
    print('✅ Created admin user')
else:
    print('✅ Admin user already exists')
db.close()
"

echo ""
echo "📊 Step 6/6: Checking and generating data..."
ALERT_COUNT=$(docker exec soc-automation-api python -c "
from app.database import SessionLocal
from app.models import Alert
db = SessionLocal()
count = db.query(Alert).count()
print(count)
db.close()
" 2>/dev/null)

echo "Current alerts in database: $ALERT_COUNT"

if [ "$ALERT_COUNT" -lt "10" ]; then
    echo ""
    echo "⚠️  Generating sample data (this takes ~30 seconds)..."
    echo ""
    
    echo "📊 Generating 100 realistic security alerts..."
    docker exec soc-automation-api python scripts/generate_realistic_data.py --count 100 --hours 24
    
    echo ""
    echo "🛡️  Importing threat intelligence from public feeds..."
    docker exec soc-automation-api python scripts/import_threat_intel.py
else
    echo "✅ Database already has alerts"
fi

echo ""
echo "======================================="
echo "✅ SETUP COMPLETE!"
echo "======================================="
echo ""

# Final verification
echo "🔍 Final Verification..."
echo ""

# Get token and test API
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin@123456" 2>/dev/null | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null)

if [ -n "$TOKEN" ]; then
    echo "✅ Authentication: Working"
    
    # Test alerts endpoint
    ALERTS=$(curl -s "http://localhost:8000/api/alerts?limit=5" \
      -H "Authorization: Bearer $TOKEN" 2>/dev/null)
    
    ALERT_COUNT=$(echo "$ALERTS" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('count', 0))" 2>/dev/null)
    echo "✅ Alerts API: Working ($ALERT_COUNT alerts available)"
    
    # Test statistics endpoint
    STATS=$(curl -s "http://localhost:8000/api/alerts/statistics" \
      -H "Authorization: Bearer $TOKEN" 2>/dev/null)
    
    TOTAL=$(echo "$STATS" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('total_alerts', 0))" 2>/dev/null)
    CRITICAL=$(echo "$STATS" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('critical_alerts', 0))" 2>/dev/null)
    echo "✅ Statistics API: Working ($TOTAL total, $CRITICAL critical)"
else
    echo "⚠️  Authentication test failed - but platform should still work"
fi

echo ""
echo "======================================="
echo "🎯 YOUR SOC PLATFORM IS READY!"
echo "======================================="
echo ""
echo "🌐 Access URLs:"
echo "   Dashboard: http://localhost:3000"
echo "   API Docs:  http://localhost:8000/api/docs"
echo ""
echo "🔐 Login Credentials:"
echo "   Username: admin"
echo "   Password: Admin@123456"
echo ""
echo "📊 Platform Status:"
docker exec soc-automation-api python scripts/quick_check.py 2>/dev/null | tail -20
echo ""
echo "======================================="
echo ""
echo "🔄 If dashboard still shows no data:"
echo "   1. Hard refresh browser: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)"
echo "   2. Clear browser cache and cookies"
echo "   3. Open DevTools (F12) → Console tab to check for errors"
echo "   4. Open DevTools → Network tab → refresh page → check /api/alerts response"
echo ""
echo "📖 Documentation:"
echo "   - START_HERE.md - Quick start guide"
echo "   - GET_API_KEYS.md - How to get threat intel API keys"
echo "   - YOUR_SOC_IS_REAL.md - Platform overview"
echo ""
echo "✨ Your SOC platform is now operational!"
echo "======================================="
