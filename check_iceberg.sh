#!/bin/bash
# Quick Iceberg Health Check Script

echo "🧊 ICEBERG HEALTH CHECK"
echo "======================="
echo ""

# 1. Check if Iceberg REST is running
echo "1️⃣  Checking Iceberg REST API..."
if curl -s http://localhost:8181/v1/config > /dev/null 2>&1; then
    echo "   ✅ Iceberg REST API is running (port 8181)"
else
    echo "   ❌ Iceberg REST API is NOT running"
fi
echo ""

# 2. Check if MinIO is running
echo "2️⃣  Checking MinIO storage..."
if curl -s http://localhost:9000/minio/health/live > /dev/null 2>&1; then
    echo "   ✅ MinIO is running (ports 9000, 9001)"
    echo "   🌐 Console: http://localhost:9001 (admin/password123)"
else
    echo "   ❌ MinIO is NOT running"
fi
echo ""

# 3. Check if PostgreSQL is running
echo "3️⃣  Checking PostgreSQL catalog..."
if docker ps | grep -q crypto-postgres; then
    echo "   ✅ PostgreSQL is running (port 5433)"
else
    echo "   ❌ PostgreSQL is NOT running"
fi
echo ""

# 4. Query Iceberg table
echo "4️⃣  Checking Iceberg table data..."
python iceberg_query.py --action stats 2>&1 | grep -E "(Total Records|No data|Error)" || echo "   ⚠️  Could not query table"
echo ""

echo "======================="
echo "📝 Manual Commands:"
echo ""
echo "  # View table stats:"
echo "  python iceberg_query.py --action stats"
echo ""
echo "  # View latest data:"
echo "  python iceberg_query.py --action latest --limit 10"
echo ""
echo "  # View data for Bitcoin:"
echo "  python iceberg_query.py --action history --coin bitcoin"
echo ""
echo "  # Calculate OHLC candles:"
echo "  python iceberg_query.py --action ohlc --coin bitcoin --interval 60"
echo ""
