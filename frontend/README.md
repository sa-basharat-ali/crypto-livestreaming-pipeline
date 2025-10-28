# 📊 Crypto Chart Dashboard - Frontend

Beautiful, real-time cryptocurrency candlestick charts built with React and TradingView Lightweight Charts.

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Open browser
http://localhost:3000
```

## 🏗️ Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── CandlestickChart.jsx    # Main chart component
│   │   ├── CandlestickChart.css
│   │   ├── PriceCard.jsx           # Sidebar price cards
│   │   └── PriceCard.css
│   ├── App.jsx                     # Main app component
│   ├── App.css
│   ├── main.jsx                    # Entry point
│   └── index.css                   # Global styles
├── index.html
├── vite.config.js
└── package.json
```

## 🎨 Features

- ✅ Real-time candlestick charts
- ✅ Multiple timeframes (1m, 5m, 15m, 1h, 4h)
- ✅ Live price updates via WebSocket
- ✅ Interactive price cards
- ✅ Volume visualization
- ✅ Responsive design
- ✅ Dark theme optimized for trading

## 🔧 Configuration

### Backend URL

By default, the frontend connects to `http://localhost:8000`.

To change, edit `vite.config.js`:

```javascript
proxy: {
  '/api': {
    target: 'http://your-backend-url:8000',
    changeOrigin: true
  }
}
```

### Chart Styling

Edit `src/components/CandlestickChart.jsx` to customize colors:

```javascript
const chart = createChart(chartContainerRef.current, {
  layout: {
    background: { color: '#161932' },  // Chart background
    textColor: '#b4b9d6',              // Text color
  }
})
```

## 📦 Dependencies

- **React** - UI framework
- **Vite** - Build tool & dev server
- **TradingView Lightweight Charts** - Charting library
- **Axios** - HTTP client

## 🛠️ Development

```bash
# Install dependencies
npm install

# Start dev server with hot reload
npm run dev

# Build for production
npm run build

# Preview production build
npm preview
```

## 🌐 API Integration

The frontend consumes these endpoints:

### REST API
- `GET /api/coins` - Available coins
- `GET /api/latest` - Latest prices
- `GET /api/ohlc/{coin}?interval=60&hours=24` - OHLC data

### WebSocket
- `ws://localhost:8000/ws/prices` - Real-time price updates

## 🎯 Component Overview

### App.jsx
Main component that:
- Manages application state
- Fetches data from API
- Handles WebSocket connections
- Renders layout

### CandlestickChart.jsx
Chart component that:
- Initializes TradingView chart
- Fetches OHLC data
- Updates in real-time
- Handles timeframe changes

### PriceCard.jsx
Price card component that:
- Displays coin info
- Shows current price
- Indicates 24h change
- Highlights selected coin

## 🎨 Styling

All components use CSS modules with dark theme:
- Background: `#0a0e27`
- Cards: `#161932`
- Borders: `#2a2e4a`
- Accent: `#2962ff`
- Green: `#26a69a`
- Red: `#ef5350`

## 🐛 Troubleshooting

### Charts not loading?
- Check backend is running on port 8000
- Check browser console for errors
- Verify API endpoints in DevTools Network tab

### WebSocket not connecting?
- Ensure backend WebSocket endpoint is accessible
- Check firewall settings
- Try refreshing the page

### Styling issues?
- Clear browser cache
- Hard refresh (Ctrl+F5 or Cmd+Shift+R)

## 📚 Learn More

- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vitejs.dev/)
- [Lightweight Charts Docs](https://tradingview.github.io/lightweight-charts/)
- [Axios Documentation](https://axios-http.com/)

## 🎉 Happy Trading!

Built with ❤️ using modern web technologies.
