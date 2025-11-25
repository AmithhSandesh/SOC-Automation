#!/bin/bash

# SOC Automation Platform - Quick Start Script

set -e

echo "======================================"
echo "SOC Automation Platform - Quick Start"
echo "======================================"
echo ""

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker is installed"
echo "✓ Docker Compose is installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  Please edit .env file with your configuration before continuing!"
    echo "   Required: API keys for VirusTotal, OTX, MISP, Wazuh, TheHive"
    echo ""
    read -p "Press Enter when ready to continue..."
fi

# Start services
echo ""
echo "Starting services..."
docker-compose up -d

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Initialize database
echo ""
echo "Initializing database..."
docker-compose exec -T api python -c "from app.database import init_db; init_db()"

# Create admin user
echo ""
echo "Creating admin user..."
docker-compose exec -T api python scripts/create_admin.py

# Generate test data (optional)
echo ""
read -p "Generate test data? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Generating test data..."
    docker-compose exec -T api python scripts/generate_test_data.py
fi

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Services:"
echo "  • API: http://localhost:8000"
echo "  • API Docs: http://localhost:8000/api/docs"
echo "  • Metrics: http://localhost:9090/metrics"
echo ""
echo "Default Credentials:"
echo "  • Username: admin"
echo "  • Password: Admin@123456"
echo ""
echo "Next Steps:"
echo "  1. Login and change the default password"
echo "  2. Configure your SIEM, TI, and case management integrations"
echo "  3. Create custom playbooks for your use cases"
echo ""
echo "View logs:"
echo "  docker-compose logs -f"
echo ""
echo "Stop services:"
echo "  docker-compose stop"
echo ""
echo "======================================"
