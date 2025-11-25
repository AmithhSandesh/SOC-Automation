#!/bin/bash

# SOC Automation Platform - Development Setup Script
# This script sets up both backend and frontend development environments

set -e  # Exit on error

echo "🚀 SOC Automation Platform - Development Setup"
echo "================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    print_error "Please run this script from the SOC-Automation directory"
    exit 1
fi

# Check prerequisites
echo "📋 Checking prerequisites..."
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python $PYTHON_VERSION found"

# Check Node.js
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi
NODE_VERSION=$(node --version)
print_success "Node.js $NODE_VERSION found"

# Check npm
if ! command -v npm &> /dev/null; then
    print_error "npm is not installed. Please install npm."
    exit 1
fi
NPM_VERSION=$(npm --version)
print_success "npm $NPM_VERSION found"

# Check Docker (optional)
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version | cut -d' ' -f3 | tr -d ',')
    print_success "Docker $DOCKER_VERSION found"
else
    print_info "Docker not found (optional for local dev)"
fi

echo ""
echo "================================================"
echo "🐍 Setting up Python backend..."
echo "================================================"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_info "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Upgrade pip
print_info "Upgrading pip..."
python -m pip install --upgrade pip --quiet
print_success "pip upgraded"

# Install Python dependencies
print_info "Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt --quiet
print_success "Python dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Creating .env file..."
    cp .env.example .env
    print_success ".env file created"
else
    print_info ".env file already exists"
fi

echo ""
echo "================================================"
echo "⚛️  Setting up React frontend..."
echo "================================================"
echo ""

cd frontend

# Install Node dependencies
print_info "Installing Node.js dependencies (this may take a few minutes)..."
npm install --silent
print_success "Node.js dependencies installed"

# Create frontend .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Creating frontend .env file..."
    cp .env.example .env
    print_success "Frontend .env file created"
else
    print_info "Frontend .env file already exists"
fi

cd ..

echo ""
echo "================================================"
echo "✅ Setup Complete!"
echo "================================================"
echo ""
echo "📚 Next Steps:"
echo ""
echo "1. Configure your environment variables:"
echo "   - Edit .env (backend config)"
echo "   - Edit frontend/.env (frontend config)"
echo ""
echo "2. Set up external services (optional):"
echo "   - MISP: Add MISP_URL and MISP_KEY to .env"
echo "   - VirusTotal: Add VT_API_KEY to .env"
echo "   - AlienVault OTX: Add OTX_API_KEY to .env"
echo "   - TheHive: Add THEHIVE_URL and THEHIVE_API_KEY to .env"
echo ""
echo "3. Start the development environment:"
echo ""
echo "   Option A - Using Docker (Recommended):"
echo "   $ docker-compose up -d"
echo ""
echo "   Option B - Manual:"
echo "   Terminal 1 (Backend):"
echo "   $ source venv/bin/activate"
echo "   $ uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "   Terminal 2 (Frontend):"
echo "   $ cd frontend"
echo "   $ npm run dev"
echo ""
echo "   Terminal 3 (Celery Worker - Optional):"
echo "   $ source venv/bin/activate"
echo "   $ celery -A app.tasks worker --loglevel=info"
echo ""
echo "   Terminal 4 (Celery Beat - Optional):"
echo "   $ source venv/bin/activate"
echo "   $ celery -A app.tasks beat --loglevel=info"
echo ""
echo "4. Access the application:"
echo "   - Web UI: http://localhost:3000"
echo "   - API Docs: http://localhost:8000/api/docs"
echo "   - Health: http://localhost:8000/health"
echo ""
echo "5. Default credentials:"
echo "   - Username: admin"
echo "   - Password: Admin@123456"
echo ""
echo "📖 For more information, see:"
echo "   - GETTING_STARTED.md"
echo "   - README.md"
echo "   - docs/API.md"
echo ""
print_success "Happy coding! 🎉"
echo ""
