#!/bin/bash

echo "======================================"
echo "  DataGuard AI - Quick Setup Script  "
echo "======================================"
echo ""

# Check Python
echo "Checking Python..."
python --version
if [ $? -ne 0 ]; then
    echo "❌ Python not found! Please install Python 3.9+"
    exit 1
fi
echo "✅ Python found"
echo ""

# Check Node
echo "Checking Node.js..."
node --version
if [ $? -ne 0 ]; then
    echo "❌ Node.js not found! Please install Node.js 18+"
    exit 1
fi
echo "✅ Node.js found"
echo ""

# Backend setup
echo "Setting up Backend..."
cd backend

echo "Creating virtual environment..."
python -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate  # For Linux/Mac
# On Windows, use: venv\Scripts\activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Setting up environment file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "⚠️  Please edit backend/.env and add your OPENAI_API_KEY"
fi

cd ..

# Frontend setup
echo ""
echo "Setting up Frontend..."
cd frontend

echo "Installing Node dependencies..."
npm install

cd ..

echo ""
echo "======================================"
echo "  ✅ Setup Complete!                 "
echo "======================================"
echo ""
echo "To run the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate  # Windows: venv\\Scripts\\activate"
echo "  python run.py"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Then open: http://localhost:5173"
echo ""
echo "⚠️  Don't forget to add OPENAI_API_KEY in backend/.env"
echo ""
