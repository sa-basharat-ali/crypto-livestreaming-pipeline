#!/bin/bash
# Quick start script for the web UI

set -e

echo "🚀 Starting Crypto Chart Dashboard"
echo "===================================="
echo ""

# Check if Docker is running
echo "1️⃣  Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop."
    exit 1
fi
echo "✅ Docker is running"
echo ""

# Check if infrastructure is running
echo "2️⃣  Checking infrastructure..."
if ! docker ps | grep -q crypto-kafka; then
    echo "⚠️  Infrastructure not running. Starting..."
    docker-compose up -d
    echo "⏳ Waiting 30 seconds for services to start..."
    sleep 30
else
    echo "✅ Infrastructure is running"
fi
echo ""

# Check backend dependencies
echo "3️⃣  Checking backend dependencies..."
cd backend
if ! python -c "import fastapi" 2>/dev/null; then
    echo "📦 Installing backend dependencies..."
    pip install -r requirements.txt
fi
echo "✅ Backend dependencies ready"
echo ""

# Check frontend dependencies
echo "4️⃣  Checking frontend dependencies..."
cd ../frontend
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies (this may take a few minutes)..."
    npm install
fi
echo "✅ Frontend dependencies ready"
echo ""

cd ..

echo "🎉 Setup Complete!"
echo ""
echo "Now open 3 separate terminals and run:"
echo ""
echo "Terminal 1 - Iceberg Writer:"
echo "  cd $(pwd)"
echo "  python iceberg_writer.py"
echo ""
echo "Terminal 2 - Backend API:"
echo "  cd $(pwd)/backend"
echo "  python app.py"
echo ""
echo "Terminal 3 - Frontend:"
echo "  cd $(pwd)/frontend"
echo "  npm run dev"
echo ""
echo "Then open: http://localhost:3000"
echo ""
echo "💡 Tip: You can also run these in tmux or screen!"
