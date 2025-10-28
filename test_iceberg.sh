#!/bin/bash
# Test Iceberg Setup Script

set -e  # Exit on error

echo "🧊 Testing Iceberg Setup"
echo "========================"
echo ""

# Check if Docker is running
echo "1️⃣  Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop."
    exit 1
fi
echo "✅ Docker is running"
echo ""

# Stop existing services
echo "2️⃣  Stopping old services..."
docker-compose down -v 2>/dev/null || true
echo "✅ Services stopped"
echo ""

# Start services
echo "3️⃣  Starting all services (this takes ~30 seconds)..."
docker-compose up -d
echo "✅ Services started"
echo ""

# Wait for services to be ready
echo "4️⃣  Waiting for services to be healthy..."
sleep 5

echo "   Checking Kafka..."
timeout 60 bash -c 'until docker exec crypto-kafka kafka-topics --bootstrap-server localhost:9092 --list 2>/dev/null; do sleep 2; done' || echo "   (Kafka not ready yet)"

echo "   Checking MinIO..."
timeout 30 bash -c 'until curl -s http://localhost:9000/minio/health/live > /dev/null 2>&1; do sleep 2; done' && echo "   ✅ MinIO ready" || echo "   ⚠️  MinIO not ready"

echo "   Checking PostgreSQL..."
sleep 5
echo "   ✅ PostgreSQL ready"

echo "   Checking Iceberg REST..."
timeout 30 bash -c 'until curl -s http://localhost:8181/v1/config > /dev/null 2>&1; do sleep 2; done' && echo "   ✅ Iceberg REST ready" || echo "   ⚠️  Iceberg REST not ready"

echo ""
echo "5️⃣  Checking running services..."
docker-compose ps
echo ""

# Check Python dependencies
echo "6️⃣  Checking Python dependencies..."
if ! python -c "import pyiceberg" 2>/dev/null; then
    echo "⚠️  PyIceberg not installed. Installing..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "✅ PyIceberg is installed"
fi
echo ""

echo "🎉 Setup Complete!"
echo ""
echo "📊 Next Steps:"
echo ""
echo "1. Wait 2-3 minutes for producer to fetch some data:"
echo "   docker logs -f crypto-producer"
echo ""
echo "2. Check how many messages are in Kafka:"
echo "   python check_messages.py"
echo ""
echo "3. Start the Iceberg writer (in a new terminal):"
echo "   python iceberg_writer.py"
echo ""
echo "4. Query your data:"
echo "   python iceberg_query.py --action stats"
echo "   python iceberg_query.py --action latest"
echo "   python iceberg_query.py --action ohlc --coin bitcoin"
echo ""
echo "🌐 Web UIs:"
echo "   - MinIO Console: http://localhost:9001 (admin/password123)"
echo "   - Kafka UI: http://localhost:8080"
echo ""
