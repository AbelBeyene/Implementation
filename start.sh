#!/bin/bash

# Quick Start Script - Run both backend and frontend

set -e

echo "=========================================="
echo "🚀 Starting AI-Driven STL to STEP Converter"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if setup has been run
if [ ! -d "backend/venv" ] || [ ! -d "frontend/node_modules" ]; then
    echo -e "${YELLOW}⚠️  Setup not complete. Running setup first...${NC}"
    bash setup.sh
    echo ""
fi

echo -e "${GREEN}Starting Backend...${NC}"
cd backend/

# Activate virtual environment and start server
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    source venv/Scripts/activate  # Windows
fi

echo "Backend starting on http://localhost:8000"
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

cd ..

sleep 2

echo ""
echo -e "${GREEN}Starting Frontend...${NC}"
cd frontend/

echo "Frontend starting on http://localhost:3000"
npm start &
FRONTEND_PID=$!

cd ..

echo ""
echo -e "${GREEN}=========================================="
echo "✓ Both servers are running!"
echo "===========================================${NC}"
echo ""
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for both processes
wait
