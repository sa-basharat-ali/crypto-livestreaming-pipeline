# 🧊 Iceberg Storage - Setup Complete

## 🎯 What We Added

**Permanent storage for crypto data using Apache Iceberg!**

Your data now lives forever in a data lake format, even when Docker restarts.

---

## 🏗️ New Architecture

```
CoinGecko API
     ↓
Producer → Kafka Topic (crypto.raw)
                ↓
         [2 consumers can read simultaneously]
                ↓
         ┌──────┴──────┐
         ↓             ↓
    Consumer      Iceberg Writer
   (Python)         ↓
                Iceberg Table
                    ↓
                MinIO (S3)
             [Permanent Storage]
```

---

## 🆕 New Services

| Service | Port | Purpose |
|---------|------|---------|
| **MinIO** | 9000, 9001 | S3-compatible storage (data files) |
| **PostgreSQL** | 5432 | Iceberg catalog metadata |
| **Iceberg REST** | 8181 | Iceberg REST catalog API |

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd crypto-dwh-project
pip install -r requirements.txt
```

### 2. Start All Services
```bash
docker-compose down  # Stop old services
docker-compose up -d # Start with Iceberg
```

**Wait 30 seconds** for all services to start.

### 3. Check Services
```bash
docker-compose ps
```

You should see:
- ✅ crypto-kafka (Kafka broker)
- ✅ crypto-producer (Auto-fetching data)
- ✅ crypto-minio (S3 storage)
- ✅ crypto-postgres (Catalog metadata)
- ✅ crypto-iceberg-rest (Iceberg API)

### 4. Start Iceberg Writer
```bash
python iceberg_writer.py
```

This will:
- ✅ Create the `crypto.raw_prices` table
- ✅ Consume from Kafka
- ✅ Write to Iceberg every 10 messages (or 30 seconds)

**Leave this running!** It should show:
```
📨 [1] Received: bitcoin @ $113,245.50
📨 [2] Received: ethereum @ $3,456.78
...
✅ Wrote 10 records to Iceberg
```

---

## 📊 Query Your Data

### Get Latest Prices
```bash
python iceberg_query.py --action latest --limit 10
```

### Get Coin History
```bash
python iceberg_query.py --action history --coin bitcoin --hours 24
```

### See All Coins
```bash
python iceberg_query.py --action all
```

### Get Statistics
```bash
python iceberg_query.py --action stats
```

### Calculate OHLC Candles (For Charts!)
```bash
python iceberg_query.py --action ohlc --coin bitcoin --interval 60
```

This generates candlestick data:
```
                     open      high       low     close        volume
fetched_at
2025-10-21 20:00  113245.5  113856.2  112890.3  113124.7  45678901234
2025-10-21 21:00  113124.7  113567.8  112456.1  113345.2  46789012345
```

---

## 🔍 Web UIs

### MinIO Console
**URL:** http://localhost:9001
**Login:** admin / password123

View your data files (Parquet format)

### Kafka UI
**URL:** http://localhost:8080

View streaming messages

---

## 🎓 What You Can Do Now

### ✅ Permanent Storage
- Data never disappears
- Survives Docker restarts
- Stored as compressed Parquet files

### ✅ Time Travel
- Query old data anytime
- Historical analysis
- Trend detection

### ✅ OHLC Calculations
- Generate candlestick data
- Ready for charting libraries
- Multiple time intervals (1min, 5min, 1hr, etc.)

### ✅ Fast Queries
- Partitioned by hour
- Efficient Parquet format
- Designed for analytics

---

## 📁 New Files

```
crypto-dwh-project/
├── iceberg_writer.py       ← Writes Kafka → Iceberg
├── iceberg_query.py        ← Query Iceberg data
├── ICEBERG_SETUP.md        ← This file
└── docker-compose.yml      ← Updated with Iceberg services
```

---

## 🎯 Data Pipeline Flow

### Writing (Real-time):
1. Producer fetches from CoinGecko every 60s
2. Sends to Kafka topic `crypto.raw`
3. Iceberg writer consumes in batches
4. Writes to `crypto.raw_prices` table
5. Stored in MinIO as Parquet files

### Reading (Anytime):
1. Query script connects to Iceberg
2. Reads from Parquet files
3. Can filter, aggregate, calculate OHLC
4. Returns data as Pandas DataFrame

---

## 🔧 Configuration

### Batch Settings
Modify `iceberg_writer.py` parameters:
```bash
python iceberg_writer.py --batch-size 20 --batch-timeout 60
```

- `--batch-size`: Records per write (default: 10)
- `--batch-timeout`: Max seconds to wait (default: 30)

### Start From Beginning
To write ALL historical messages from Kafka:

Edit `iceberg_writer.py` line 27:
```python
auto_offset_reset='earliest',  # Change from 'latest'
```

---

## 🧪 Testing

### 1. Check if data is written:
```bash
python iceberg_query.py --action stats
```

Expected output:
```
Total Records: 50
Unique Coins: 5
Time Range: 2025-10-21 20:30:24 to 2025-10-21 21:35:18
Data Points per Coin: 10
```

### 2. View raw files in MinIO:
1. Open http://localhost:9001
2. Login: admin / password123
3. Navigate to `warehouse` bucket
4. See Parquet files organized by hour

---

## 🚨 Troubleshooting

### Iceberg writer fails to connect:
```bash
# Check if all services are running
docker-compose ps

# Restart Iceberg services
docker-compose restart iceberg-rest postgres minio
```

### No data in Iceberg:
```bash
# Check Kafka has messages
python check_messages.py

# Check writer is running
python iceberg_writer.py

# Make sure producer is working
docker logs crypto-producer
```

### Dependencies error:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

---

## 🎯 Next Steps for Live Chart

Now that you have permanent storage, you can:

### 1. Query OHLC data for charts
```python
python iceberg_query.py --action ohlc --coin bitcoin --interval 5
```

### 2. Build FastAPI backend
- Endpoint: `/api/ohlc/{coin}/{interval}`
- Query Iceberg for historical candles
- Stream live updates via WebSocket from Kafka

### 3. Build React frontend
- Use Lightweight Charts (TradingView)
- Load historical candles from API
- Subscribe to WebSocket for live updates

---

## 💡 Key Benefits

### vs. Just Kafka:
- ✅ Data persists forever (Kafka only keeps recent)
- ✅ Can query old data (Kafka is forward-only)
- ✅ Efficient storage (compressed Parquet)
- ✅ Analytics-ready (SQL queries with Trino)

### vs. Just Database:
- ✅ Handles massive scale (petabytes)
- ✅ Time travel (query past states)
- ✅ Schema evolution (add columns without breaking)
- ✅ Open format (not locked to one vendor)

---

## 🎉 Success!

You now have a **production-grade data lake** for crypto data!

**Architecture matches what companies use:**
- Netflix: Iceberg for analytics
- Apple: Iceberg for data lakes
- Adobe: Iceberg for big data
- Airbnb: Iceberg for ML pipelines

Ready to build the web UI? 🚀
