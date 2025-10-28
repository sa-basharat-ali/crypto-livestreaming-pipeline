# 🚀 Crypto Data Platform

> **Production-grade cryptocurrency data platform with real-time streaming, data lake storage, and live web dashboard**

Built with Apache Kafka, Apache Iceberg, FastAPI, and React.

![Status](https://img.shields.io/badge/Status-Production%20Ready-green)
![Phase](https://img.shields.io/badge/Phase-5%20Complete-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎯 What This Is

A **complete, full-stack cryptocurrency data platform** that:

- ✅ **Fetches** real-time crypto prices from CoinGecko
- ✅ **Streams** data through Apache Kafka
- ✅ **Stores** permanently in a data lake (Apache Iceberg + MinIO)
- ✅ **Serves** via REST API and WebSocket (FastAPI)
- ✅ **Displays** in a beautiful web dashboard (React + TradingView charts)

**This is production-grade technology used by Netflix, Uber, Apple, and LinkedIn!**

---

## 📸 Preview

```
┌─────────────────────────────────────────────┐
│  📊 Crypto Chart Dashboard                 │
├─────────────────────────────────────────────┤
│  Sidebar          │  Main Chart             │
│  ┌─────────┐     │  ╔═══════════════════╗  │
│  │ Bitcoin │     │  ║                   ║  │
│  │ $113,245│     │  ║   📈 Candlestick  ║  │
│  │ ▲ +2.5% │     │  ║   Real-time Chart ║  │
│  └─────────┘     │  ║   with Volume     ║  │
│  ┌─────────┐     │  ║                   ║  │
│  │Ethereum │     │  ╚═══════════════════╝  │
│  │ $3,456  │     │  [1m][5m][15m][1h][4h]  │
│  │ ▼ -1.2% │     │                          │
│  └─────────┘     │                          │
└─────────────────────────────────────────────┘
```

---

## ⚡ Quick Start (5 Minutes)

```bash
# 1. Clone and navigate
cd crypto-dwh-project

# 2. Start infrastructure
docker-compose up -d && sleep 30

# 3. Start Iceberg writer (Terminal 1)
python iceberg_writer.py

# 4. Start backend (Terminal 2)
cd backend && python app.py

# 5. Start frontend (Terminal 3)
cd frontend && npm install && npm run dev

# 6. Open browser
# http://localhost:3000
```

**🎉 You're live!**

---

## 🏗️ Architecture

```
CoinGecko API
     ↓
🐍 Producer (Docker) → 📨 Kafka → 📝 Iceberg Writer → 💾 MinIO (S3)
                          ↓                                  ↓
                    [Live Stream]                    [Permanent Storage]
                          ↓                                  ↓
                    ⚡ FastAPI Backend ←────────────────────┘
                    (REST + WebSocket)
                          ↓
                    ⚛️  React Frontend
                    (TradingView Charts)
                          ↓
                    🌐 http://localhost:3000
```

**[See detailed architecture →](ARCHITECTURE.md)**

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[COMPLETE_GUIDE.md](COMPLETE_GUIDE.md)** | 📖 **Start here!** Complete walkthrough |
| **[STATUS.md](STATUS.md)** | 📊 Current project status |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | 🏗️ System architecture diagrams |
| **[WEB_UI_SETUP.md](WEB_UI_SETUP.md)** | 🌐 Web UI detailed guide |
| **[ICEBERG_SETUP.md](ICEBERG_SETUP.md)** | 🧊 Iceberg data lake guide |
| **[QUICKSTART.md](QUICKSTART.md)** | ⚡ Quick reference commands |
| **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** | 🎓 Learning guide |

---

## 🎯 Features

### Data Pipeline
- [x] Real-time data ingestion from CoinGecko
- [x] Apache Kafka message streaming
- [x] Apache Iceberg data lake storage
- [x] MinIO S3-compatible object storage
- [x] Automatic schema management
- [x] ACID transactions
- [x] Time-travel queries

### Web Dashboard
- [x] Live candlestick charts (TradingView style)
- [x] Multiple timeframes (1m, 5m, 15m, 1h, 4h)
- [x] Real-time price updates via WebSocket
- [x] Interactive price cards
- [x] Volume visualization
- [x] Responsive dark theme
- [x] Multiple coin support

### API
- [x] REST API with auto-documentation
- [x] OHLC candlestick endpoint
- [x] Historical data queries
- [x] Real-time WebSocket streaming
- [x] Statistics and analytics
- [x] CORS enabled

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Data Ingestion** | Python, Requests, Docker |
| **Message Broker** | Apache Kafka, Zookeeper |
| **Data Lake** | Apache Iceberg, PyIceberg |
| **Object Storage** | MinIO (S3-compatible) |
| **Metadata** | PostgreSQL |
| **Backend** | FastAPI, Uvicorn, WebSockets |
| **Frontend** | React, Vite, TradingView Charts |
| **Infrastructure** | Docker, Docker Compose |

---

## 🌐 Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| **Dashboard** | http://localhost:3000 | Main web UI |
| **Backend API** | http://localhost:8000 | REST API |
| **API Docs** | http://localhost:8000/docs | Interactive docs |
| **Kafka UI** | http://localhost:8080 | View messages |
| **MinIO** | http://localhost:9001 | View data files |

---

## 🔧 Common Commands

```bash
# Check services status
docker-compose ps

# View logs
docker logs -f crypto-producer
docker logs -f crypto-kafka

# Check data
python check_messages.py
python iceberg_query.py --action stats

# Restart services
docker-compose restart

# Fresh start
docker-compose down -v
docker-compose up -d
```

---

## 🚨 Troubleshooting

### No data in dashboard?
```bash
# Check pipeline
python check_messages.py          # Kafka has data?
docker logs crypto-producer        # Producer working?
python iceberg_query.py --action stats  # Iceberg has data?
```

### Services won't start?
```bash
# Check Docker
docker info

# Restart
docker-compose down
docker-compose up -d
```

**[Full troubleshooting guide →](COMPLETE_GUIDE.md#troubleshooting)**

---

## 🎉 What Makes This Special

### ✅ Production-Grade
- Used by Fortune 500 companies
- Battle-tested technologies
- Fault-tolerant architecture

### ✅ Real-Time + Historical
- Live updates via Kafka
- Permanent storage via Iceberg
- Best of both worlds

### ✅ Scalable
- Add more consumers
- Increase partitions
- Deploy to cloud

### ✅ Beautiful UI
- Professional charts
- Smooth animations
- Responsive design

---

## 🏆 Credits

Technologies used by:
- **Netflix** - Kafka + Iceberg for analytics
- **Apple** - Iceberg for data lakes
- **Uber** - Kafka for real-time streaming
- **LinkedIn** - Created Kafka!

**You're using professional tools!** 🚀

---

## 📝 License

MIT License - Feel free to use, modify, and share!

---

**Questions? Check the [COMPLETE_GUIDE.md](COMPLETE_GUIDE.md) for everything you need!**

*Built with ❤️ for learning and growth*
