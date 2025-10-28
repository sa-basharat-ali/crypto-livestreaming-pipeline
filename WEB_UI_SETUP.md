# 🌐 Web UI Setup Guide

## 📊 Live Crypto Chart Dashboard

Beautiful, real-time candlestick charts with TradingView-style interface!

---

## 🎯 What You're Building

```
┌─────────────────────────────────────────────┐
│  📊 Crypto Chart Dashboard                 │
├─────────────────────────────────────────────┤
│  Sidebar          │  Main Chart             │
│  ┌─────────┐     │  ┌───────────────────┐  │
│  │ Bitcoin │     │  │                   │  │
│  │ $113,245│     │  │   Candlestick     │  │
│  │ ▲ +2.5% │     │  │   Chart with      │  │
│  └─────────┘     │  │   Live Updates    │  │
│  ┌─────────┐     │  │                   │  │
│  │Ethereum │     │  └───────────────────┘  │
│  │ $3,456  │     │                          │
│  │ ▼ -1.2% │     │  [1m] [5m] [15m] [1h]   │
│  └─────────┘     │                          │
└─────────────────────────────────────────────┘
```

---

## ⚡ Quick Start

### 1. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies
```bash
cd ../frontend
npm install
```

### 3. Make Sure Infrastructure is Running
```bash
cd ..
docker-compose ps
```

You should see these services running:
- ✅ crypto-kafka
- ✅ crypto-producer
- ✅ crypto-minio
- ✅ crypto-postgres
- ✅ crypto-iceberg-rest

If not running:
```bash
docker-compose up -d
```

### 4. Start Iceberg Writer (if not already running)
```bash
# In a separate terminal
python iceberg_writer.py
```

### 5. Start Backend API
```bash
# In a separate terminal
cd backend
python app.py
```

You should see:
```
🚀 Starting Crypto Chart API...
📊 API: http://localhost:8000
📝 Docs: http://localhost:8000/docs
```

### 6. Start Frontend
```bash
# In another terminal
cd frontend
npm run dev
```

You should see:
```
  VITE v5.0.11  ready in 423 ms

  ➜  Local:   http://localhost:3000/
```

### 7. Open in Browser
Navigate to: **http://localhost:3000**

🎉 You should see your live crypto chart dashboard!

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                  Browser                        │
│              http://localhost:3000              │
└─────────────────┬───────────────────────────────┘
                  │
                  ↓ HTTP + WebSocket
┌─────────────────────────────────────────────────┐
│              FastAPI Backend                    │
│           http://localhost:8000                 │
│                                                 │
│  • REST API (OHLC, prices, stats)              │
│  • WebSocket (real-time updates)               │
│  • Kafka consumer (live prices)                │
│  • Iceberg queries (historical data)           │
└─────────────┬──────────────┬────────────────────┘
              │              │
              ↓              ↓
        ┌─────────┐    ┌─────────┐
        │  Kafka  │    │ Iceberg │
        │ (Live)  │    │ (History)│
        └─────────┘    └─────────┘
```

---

## 📡 API Endpoints

### REST API

**Base URL:** `http://localhost:8000`

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/api/coins` | GET | Get available coins |
| `/api/latest` | GET | Latest prices for all coins |
| `/api/ohlc/{coin_id}` | GET | OHLC candlestick data |
| `/api/history/{coin_id}` | GET | Price history |
| `/api/stats` | GET | Overall statistics |
| `/docs` | GET | Interactive API documentation |

### WebSocket

**Endpoint:** `ws://localhost:8000/ws/prices`

Sends real-time price updates as they arrive from Kafka.

**Example message:**
```json
{
  "coin_id": "bitcoin",
  "name": "Bitcoin",
  "symbol": "btc",
  "price": 113245.50,
  "change_24h": 2.45,
  "high_24h": 115000.00,
  "low_24h": 110000.00,
  "timestamp": "2025-10-25T20:30:24Z"
}
```

---

## 🎨 Features

### ✅ Live Candlestick Charts
- TradingView Lightweight Charts library
- Professional-grade charting
- Smooth animations
- Volume bars

### ✅ Multiple Timeframes
- 1 minute
- 5 minutes
- 15 minutes
- 1 hour
- 4 hours

### ✅ Real-time Updates
- WebSocket connection for live prices
- Auto-updating charts
- Instant price changes

### ✅ Beautiful UI
- Dark theme optimized for trading
- Responsive design
- Smooth transitions
- Interactive price cards

### ✅ Price Cards
- Current price
- 24h change percentage
- 24h high/low range
- Click to select coin

---

## 🔧 Customization

### Change Chart Colors

Edit `frontend/src/components/CandlestickChart.jsx`:

```javascript
const candleSeries = chart.addCandlestickSeries({
  upColor: '#26a69a',      // Green for up candles
  downColor: '#ef5350',    // Red for down candles
  wickUpColor: '#26a69a',
  wickDownColor: '#ef5350',
})
```

### Add More Timeframes

Edit `frontend/src/App.jsx`:

```javascript
const intervals = [
  { label: '1m', value: 1 },
  { label: '5m', value: 5 },
  { label: '30m', value: 30 },  // Add this
  { label: '1h', value: 60 },
  { label: '1d', value: 1440 },  // Add this
]
```

### Change Theme Colors

Edit `frontend/src/index.css` and component CSS files.

---

## 📊 How It Works

### Data Flow

1. **Producer** fetches crypto data every 60s from CoinGecko
2. **Kafka** streams the data in real-time
3. **Iceberg Writer** persists data to MinIO
4. **Backend API** serves two types of data:
   - **Historical:** Queries Iceberg for OHLC candles
   - **Live:** Consumes from Kafka for real-time updates
5. **Frontend** displays:
   - Charts from Iceberg OHLC data
   - Live updates via WebSocket

### OHLC Calculation

The backend calculates OHLC (Open, High, Low, Close) candles:

```python
# Resample price data to intervals
ohlc = df['current_price'].resample(f'{interval}T').ohlc()
volume = df['total_volume'].resample(f'{interval}T').mean()
```

This creates candlestick data for any timeframe!

---

## 🐛 Troubleshooting

### Backend won't start?

**Error:** `pyiceberg not found`
```bash
cd backend
pip install -r requirements.txt
```

**Error:** `Cannot connect to Iceberg`
- Make sure Docker services are running: `docker-compose ps`
- Restart Iceberg: `docker-compose restart iceberg-rest`

### Frontend won't start?

**Error:** `command not found: npm`
```bash
# Install Node.js from https://nodejs.org
# Then:
cd frontend
npm install
```

**Error:** `Cannot GET /api/ohlc/bitcoin`
- Make sure backend is running on port 8000
- Check backend terminal for errors

### No data in charts?

1. **Check if Iceberg has data:**
   ```bash
   python iceberg_query.py --action stats
   ```

2. **Make sure writer is running:**
   ```bash
   python iceberg_writer.py
   ```

3. **Wait a few minutes** for data to accumulate

4. **Check backend logs** for errors

### WebSocket not connecting?

- Check browser console (F12)
- Make sure backend is running
- Try refreshing the page

---

## 🎯 Development Tips

### Hot Reload

Both frontend and backend support hot reload:
- **Frontend:** Auto-reloads on file changes
- **Backend:** Restart to see changes (or use `uvicorn --reload`)

### API Documentation

Visit `http://localhost:8000/docs` for interactive API docs:
- Test endpoints
- See request/response formats
- Try different parameters

### Browser DevTools

Press F12 to open DevTools:
- **Console:** See WebSocket messages and errors
- **Network:** See API requests
- **Application:** See WebSocket connection status

---

## 📈 Next Steps

### Add More Features

1. **Price Alerts**
   - Set target prices
   - Get notifications

2. **Technical Indicators**
   - Moving averages (MA, EMA)
   - RSI, MACD, Bollinger Bands

3. **Multiple Charts**
   - Compare coins side-by-side

4. **Historical Analysis**
   - Date range selector
   - Export data

5. **User Preferences**
   - Save favorite coins
   - Custom themes
   - Layout customization

---

## 🎉 You Did It!

You now have a **production-grade crypto chart dashboard** with:
- ✅ Real-time data streaming
- ✅ Historical data storage
- ✅ Professional candlestick charts
- ✅ Beautiful, responsive UI
- ✅ WebSocket live updates

**This is what trading platforms use!** 📊🚀

---

## 📚 Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React + Vite |
| **Charts** | TradingView Lightweight Charts |
| **Backend** | FastAPI + Python |
| **Streaming** | Apache Kafka |
| **Storage** | Apache Iceberg + MinIO |
| **Real-time** | WebSockets |

---

## 🔗 Resources

- **Lightweight Charts Docs:** https://tradingview.github.io/lightweight-charts/
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **React Docs:** https://react.dev/
- **Iceberg Docs:** https://iceberg.apache.org/

Enjoy your dashboard! 🎊
