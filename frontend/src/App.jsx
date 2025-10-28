import { useState, useEffect } from 'react'
import axios from 'axios'
import CandlestickChart from './components/CandlestickChart'
import PriceCard from './components/PriceCard'
import './App.css'

function App() {
  const [coins, setCoins] = useState([])
  const [selectedCoin, setSelectedCoin] = useState('bitcoin')
  const [interval, setInterval] = useState(60)
  const [latestPrices, setLatestPrices] = useState({})
  const [stats, setStats] = useState(null)
  const [ws, setWs] = useState(null)

  // Fetch available coins
  useEffect(() => {
    axios.get('/api/coins')
      .then(res => {
        if (res.data.coins) {
          setCoins(res.data.coins)
        }
      })
      .catch(err => console.error('Error fetching coins:', err))
  }, [])

  // Fetch latest prices
  useEffect(() => {
    const fetchPrices = () => {
      axios.get('/api/latest')
        .then(res => {
          if (res.data.prices) {
            const priceMap = {}
            res.data.prices.forEach(p => {
              priceMap[p.coin_id] = p
            })
            setLatestPrices(priceMap)
          }
        })
        .catch(err => console.error('Error fetching prices:', err))
    }

    fetchPrices()
    const interval = setInterval(fetchPrices, 5000) // Poll every 5 seconds

    return () => clearInterval(interval)
  }, [])

  // WebSocket for real-time updates
  useEffect(() => {
    const websocket = new WebSocket('ws://localhost:8000/ws/prices')

    websocket.onopen = () => {
      console.log('✅ WebSocket connected')
    }

    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data)
      setLatestPrices(prev => ({
        ...prev,
        [data.coin_id]: data
      }))
    }

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error)
    }

    websocket.onclose = () => {
      console.log('WebSocket disconnected')
    }

    setWs(websocket)

    return () => {
      websocket.close()
    }
  }, [])

  // Fetch stats
  useEffect(() => {
    axios.get('/api/stats')
      .then(res => {
        if (!res.data.error) {
          setStats(res.data)
        }
      })
      .catch(err => console.error('Error fetching stats:', err))
  }, [])

  const intervals = [
    { label: '1m', value: 1 },
    { label: '5m', value: 5 },
    { label: '15m', value: 15 },
    { label: '1h', value: 60 },
    { label: '4h', value: 240 },
  ]

  return (
    <div className="app">
      <header className="header">
        <h1>📊 Crypto Chart Dashboard</h1>
        <div className="stats">
          {stats && (
            <>
              <span>📈 {stats.total_records} Records</span>
              <span>🪙 {stats.unique_coins} Coins</span>
            </>
          )}
        </div>
      </header>

      <div className="main-content">
        {/* Sidebar with price cards */}
        <aside className="sidebar">
          <h2>💰 Live Prices</h2>
          <div className="price-cards">
            {Object.values(latestPrices).map(coin => (
              <PriceCard
                key={coin.coin_id}
                coin={coin}
                isSelected={coin.coin_id === selectedCoin}
                onClick={() => setSelectedCoin(coin.coin_id)}
              />
            ))}
          </div>
        </aside>

        {/* Main chart area */}
        <main className="chart-area">
          <div className="chart-controls">
            <div className="coin-selector">
              <label>Coin:</label>
              <select
                value={selectedCoin}
                onChange={(e) => setSelectedCoin(e.target.value)}
              >
                {coins.map(coin => (
                  <option key={coin.coin_id} value={coin.coin_id}>
                    {coin.name} ({coin.symbol.toUpperCase()})
                  </option>
                ))}
              </select>
            </div>

            <div className="interval-selector">
              <label>Interval:</label>
              {intervals.map(int => (
                <button
                  key={int.value}
                  className={interval === int.value ? 'active' : ''}
                  onClick={() => setInterval(int.value)}
                >
                  {int.label}
                </button>
              ))}
            </div>
          </div>

          <CandlestickChart
            coinId={selectedCoin}
            interval={interval}
            latestPrice={latestPrices[selectedCoin]}
          />
        </main>
      </div>
    </div>
  )
}

export default App
