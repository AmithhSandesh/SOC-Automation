#!/bin/bash

echo "=================================="
echo "🚀 SOC Platform Quick Start"
echo "=================================="
echo ""

# Check if Docker is running
if ! docker ps > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop first."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Make scripts executable
chmod +x scripts/*.py 2>/dev/null
chmod +x scripts/*.sh 2>/dev/null

echo "📦 Step 1: Starting services..."
docker compose up -d
echo "   Waiting for services to be ready..."
sleep 10

echo ""
echo "📊 Step 2: Generating realistic security data..."
docker exec soc-automation-api python scripts/generate_realistic_data.py --count 50 --hours 24

echo ""
echo "🔍 Step 3: Importing real threat intelligence..."
docker exec soc-automation-api python scripts/import_threat_intel.py

echo ""
echo "=================================="
echo "✅ SOC Platform is ready!"
echo "=================================="
echo ""
echo "🌐 Access Points:"
echo "   • Web UI:      http://localhost:3000"
echo "   • API:         http://localhost:8000"
echo "   • API Docs:    http://localhost:8000/api/docs"
echo ""
echo "🔐 Default Credentials:"
echo "   • Username:    admin"
echo "   • Password:    Admin@123456"
echo ""
echo "📈 What's Available:"
echo "   ✓ 50 realistic security alerts"
echo "   ✓ Real threat intelligence data"
echo "   ✓ Multiple attack scenarios"
echo "   ✓ Threat enrichment ready"
echo ""
echo "📚 Next Steps:"
echo "   1. Open http://localhost:3000 in your browser"
echo "   2. Login with admin credentials"
echo "   3. Explore the dashboard and alerts"
echo "   4. Check REAL_SOC_SETUP.md for production setup"
echo ""
echo "🆘 Need Help?"
echo "   • Documentation: REAL_SOC_SETUP.md"
echo "   • View logs: docker logs soc-automation-api"
echo "   • Restart: docker compose restart"
echo ""
