# 🚀 Quick Start Guide

## ⚡ 5-Minute Setup

### 1. Start Everything
```bash
./test_iceberg.sh
```

Wait ~30 seconds for all services to start.

---

### 2. Start Writing Data to Iceberg
Open a new terminal:
```bash
python iceberg_writer.py
```

Leave this running! It will:
- ✅ Create the Iceberg table automatically
- ✅ Consume from Kafka
- ✅ Write batches to MinIO storage
- ✅ Show progress in real-time

---

### 3. Query Your Data
Open another terminal:
```bash
# See statistics
python iceberg_query.py --action stats

# Latest prices
python iceberg_query.py --action latest

# Get candlestick data (OHLC)
python iceberg_query.py --action ohlc --coin bitcoin --interval 60
```

---

## 🌐 Web Interfaces

**MinIO Console** (View data files)
http://localhost:9001
Login: `admin` / `password123`

**Kafka UI** (View streaming messages)
http://localhost:8080

---

## 📊 Architecture

```
CoinGecko API (every 60s)
    ↓
Producer (Docker)
    ↓
Kafka Topic: crypto.raw
    ↓
Iceberg Writer (Python)
    ↓
Iceberg Table: crypto.raw_prices
    ↓
MinIO Storage (Parquet files)
    ↓
Query with Python/Trino/Spark
```

---

## 🎯 What You Can Do Now

### ✅ Permanent Storage
Your crypto data is stored forever in Parquet format in MinIO.

### ✅ OHLC Calculations
Generate candlestick data for any timeframe:
```bash
# 1-minute candles
python iceberg_query.py --action ohlc --coin bitcoin --interval 1

# 5-minute candles
python iceberg_query.py --action ohlc --coin bitcoin --interval 5

# 1-hour candles
python iceberg_query.py --action ohlc --coin bitcoin --interval 60
```

### ✅ Historical Queries
Query any time period:
```bash
# Last 24 hours
python iceberg_query.py --action history --coin bitcoin --hours 24

# Last week
python iceberg_query.py --action history --coin bitcoin --hours 168
```

### ✅ Real-time Streaming
Kafka still has live data for real-time updates!

---

## 🔧 Common Commands

```bash
# View all services
docker-compose ps

# View producer logs
docker logs -f crypto-producer

# View iceberg writer logs (if running in background)
# (keep it running in a terminal window instead)

# Stop everything
docker-compose down

# Stop and delete all data (fresh start)
docker-compose down -v

# Restart services
docker-compose restart
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| [docker-compose.yml](docker-compose.yml) | Infrastructure setup |
| [producer.py](producer.py) | Fetches data from CoinGecko |
| [iceberg_writer.py](iceberg_writer.py) | Writes Kafka → Iceberg |
| [iceberg_query.py](iceberg_query.py) | Query Iceberg data |
| [ICEBERG_SETUP.md](ICEBERG_SETUP.md) | Detailed Iceberg guide |
| [STATUS.md](STATUS.md) | Current project status |

---

## 🎯 Next Steps

### Option 1: Build Web UI (Recommended!)
Create a live candlestick chart dashboard:
- FastAPI backend
- React frontend
- TradingView-style charts
- Real-time updates

### Option 2: Add More Coins
Edit [producer.py](producer.py:19) to fetch more cryptocurrencies.

### Option 3: Add Trino
Query with SQL for advanced analytics.

---

## ❓ Troubleshooting

### No data in Iceberg?
1. Check Kafka has messages: `python check_messages.py`
2. Check producer is running: `docker logs crypto-producer`
3. Make sure writer is running: `python iceberg_writer.py`
4. Wait 2-3 minutes for data to accumulate

### Services won't start?
1. Make sure Docker Desktop is running
2. Run: `docker-compose down -v`
3. Run: `docker-compose up -d`
4. Wait 30 seconds

### Python import errors?
```bash
pip install -r requirements.txt
```

---

## 🎉 You're Ready!

You now have a production-grade data lake for cryptocurrency data.

**Next:** Build the live chart UI! 📊
