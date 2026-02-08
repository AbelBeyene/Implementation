#!/bin/bash

# Setup Script for AI-Driven STL to STEP Converter
# This script automates the initial setup of both backend and frontend

set -e  # Exit on error

echo "=========================================="
echo "🚀 AI-Driven STL to STEP Converter Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'  # No Color

# Detect OS
OS="$(uname -s)"
case "${OS}" in
    Linux*) PLATFORM="Linux";;
    Darwin*) PLATFORM="Mac";;
    MSYS*|MINGW*|CYGWIN*) PLATFORM="Windows";;
    *) PLATFORM="UNKNOWN";;
esac

echo -e "${YELLOW}Detected Platform: $PLATFORM${NC}"
echo ""

# ============================================
# Backend Setup
# ============================================
echo -e "${GREEN}[1/4] Setting up Backend...${NC}"
echo ""

cd backend/

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Found Python $PYTHON_VERSION${NC}"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
if [ "$PLATFORM" = "Windows" ]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Install dependencies
echo "Installing Python dependencies..."
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create necessary directories
echo "Creating directories..."
mkdir -p uploads outputs models
echo -e "${GREEN}✓ Directories created${NC}"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created (update with your API keys)${NC}"
else
    echo -e "${YELLOW}⚠ .env file already exists${NC}"
fi

# Test database initialization
echo "Initializing database..."
python3 -c "from mapping_database import MappingDatabase; db = MappingDatabase(); db.close(); print('Database initialized')" > /dev/null 2>&1
echo -e "${GREEN}✓ Database initialized${NC}"

cd ..
echo ""

# ============================================
# Frontend Setup
# ============================================
echo -e "${GREEN}[2/4] Setting up Frontend...${NC}"
echo ""

cd frontend/

# Check Node version
echo "Checking Node.js version..."
if ! command -v node &> /dev/null; then
    echo -e "${RED}✗ Node.js not found. Please install Node.js 16+ first.${NC}"
    exit 1
fi
NODE_VERSION=$(node --version)
echo -e "${GREEN}✓ Found $NODE_VERSION${NC}"

# Check npm version
echo "Checking npm version..."
NPM_VERSION=$(npm --version)
echo -e "${GREEN}✓ Found npm $NPM_VERSION${NC}"

# Install dependencies
echo "Installing npm packages..."
npm install --quiet
echo -e "${GREEN}✓ npm dependencies installed${NC}"

cd ..
echo ""

# ============================================
# Summary
# ============================================
echo -e "${GREEN}[3/4] Setup Complete!${NC}"
echo ""

echo -e "${YELLOW}=== Next Steps ===${NC}"
echo ""
echo "1. Backend Setup:"
echo "   cd backend/"
echo "   source venv/bin/activate  # (or venv\\Scripts\\activate on Windows)"
echo "   uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "2. Frontend Setup (in new terminal):"
echo "   cd frontend/"
echo "   npm start"
echo ""
echo "3. Open your browser:"
echo "   Frontend: http://localhost:3000"
echo "   Backend: http://localhost:8000"
echo ""

echo -e "${YELLOW}=== Configuration ===${NC}"
echo ""
echo "Edit backend/.env to add:"
echo "  - OPENAI_API_KEY (optional)"
echo "  - ANTHROPIC_API_KEY (optional)"
echo ""

# ============================================
# Test Connectivity
# ============================================
echo -e "${GREEN}[4/4] Testing Setup...${NC}"
echo ""

echo "Testing Python environment..."
python3 -c "import fastapi; import sklearn; import numpy" 2>/dev/null && echo -e "${GREEN}✓ Python dependencies OK${NC}" || echo -e "${RED}✗ Python dependencies missing${NC}"

echo "Testing Node environment..."
node -v > /dev/null 2>&1 && echo -e "${GREEN}✓ Node.js OK${NC}" || echo -e "${RED}✗ Node.js not available${NC}"

echo ""
echo -e "${GREEN}=========================================="
echo "✓ Setup Complete! Ready to start development."
echo "===========================================${NC}"
echo ""
echo "For detailed documentation, see:"
echo "  - README.md (main project)"
echo "  - backend/README.md (backend docs)"
echo "  - frontend/README.md (frontend docs)"
echo ""
