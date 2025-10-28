import React, { useState, useEffect } from 'react';
import './App.css';
import CandlestickChart from './components/CandlestickChart';
import CoinList from './components/CoinList';
import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [coins, setCoins] = useState([]);
  const [selectedCoin, setSelectedCoin] = useState(null);
  const [ticker, setTicker] = useState(null);
  const [interval, setInterval] = useState('1m');
  const [loading, setLoading] = useState(true);

  // Fetch available coins
  useEffect(() => {
    const fetchCoins = async () => {
      try {
        const response = await axios.get(`${API_BASE}/api/coins`);
        const coinsData = response.data.coins || response.data;
        setCoins(coinsData);
        if (coinsData.length > 0) {
          setSelectedCoin(coinsData[0].coin_id);
        }
        setLoading(false);
      } catch (error) {
        console.error('Error fetching coins:', error);
        setLoading(false);
      }
    };

    fetchCoins();
    const interval = setInterval(fetchCoins, 60000); // Refresh every minute

    return () => clearInterval(interval);
  }, []);

  // Fetch ticker data for selected coin
  useEffect(() => {
    if (!selectedCoin) return;

    const fetchTicker = async () => {
      try {
        const response = await axios.get(`${API_BASE}/api/ticker/${selectedCoin}`);
        setTicker(response.data);
      } catch (error) {
        console.error('Error fetching ticker:', error);
      }
    };

    fetchTicker();
    const interval = setInterval(fetchTicker, 5000); // Update every 5 seconds

    return () => clearInterval(interval);
  }, [selectedCoin]);

  const formatPrice = (price) => {
    if (!price) return '0.00';
    return price.toLocaleString('en-US', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  };

  const formatChange = (change) => {
    if (!change) return '0.00';
    const sign = change >= 0 ? '+' : '';
    return `${sign}${change.toFixed(2)}%`;
  };

  if (loading) {
    return (
      <div className="app">
        <div className="loading">Loading crypto data...</div>
      </div>
    );
  }

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="logo">
          <span style={{marginRight: '8px'}}>⚡</span>
          REAL-TIME CRYPTO STREAMING PIPELINE
        </div>

        {ticker && (
          <div className="header-stats">
            <div className="stat">
              <div className="stat-label">24h Volume</div>
              <div className="stat-value">
                ${(ticker.volume / 1e9).toFixed(2)}B
              </div>
            </div>
            <div className="stat">
              <div className="stat-label">Market Cap</div>
              <div className="stat-value">
                ${(ticker.market_cap / 1e9).toFixed(2)}B
              </div>
            </div>
            <div className="stat">
              <div className="stat-label">24h Change</div>
              <div className={`stat-value ${ticker.change_24h >= 0 ? 'green' : 'red'}`}>
                {formatChange(ticker.change_24h)}
              </div>
            </div>
          </div>
        )}

        <div className="live-indicator">
          <div className="live-dot"></div>
          <span>LIVE</span>
        </div>
      </header>

      {/* Main Content */}
      <div className="main-content">
        {/* Sidebar */}
        <CoinList
          coins={coins}
          selectedCoin={selectedCoin}
          onSelectCoin={setSelectedCoin}
        />

        {/* Chart Section */}
        <div className="chart-section">
          {selectedCoin && ticker && (
            <>
              <div className="chart-header">
                <div className="chart-title">
                  <span className="chart-coin-name">{ticker.name}</span>
                  <span className="chart-coin-symbol">{ticker.symbol.toUpperCase()}</span>
                </div>

                <div className="chart-price-info">
                  <div className="chart-price">
                    ${formatPrice(ticker.price)}
                  </div>
                  <div className={`chart-change ${ticker.change_24h >= 0 ? 'positive' : 'negative'}`}>
                    {formatChange(ticker.change_24h)}
                  </div>
                </div>

                <div className="chart-controls">
                  {['1m', '5m', '15m', '1h', '4h', '1d'].map((int) => (
                    <button
                      key={int}
                      className={`interval-btn ${interval === int ? 'active' : ''}`}
                      onClick={() => setInterval(int)}
                    >
                      {int}
                    </button>
                  ))}
                </div>
              </div>

              <div className="chart-container">
                <CandlestickChart
                  coinId={selectedCoin}
                  interval={interval}
                />
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
