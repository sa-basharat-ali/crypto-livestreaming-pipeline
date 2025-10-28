import React from 'react';

function CoinList({ coins, selectedCoin, onSelectCoin }) {
  const formatPrice = (price) => {
    if (!price) return '$0.00';
    if (price >= 1000) return `$${price.toLocaleString('en-US', { maximumFractionDigits: 0 })}`;
    if (price >= 1) return `$${price.toFixed(2)}`;
    return `$${price.toFixed(6)}`;
  };

  const formatChange = (change) => {
    if (!change) return '0.00%';
    return `${change > 0 ? '+' : ''}${change.toFixed(2)}%`;
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2 className="sidebar-title">Markets</h2>
      </div>
      <ul className="coin-list">
        {coins.map((coin) => (
          <li
            key={coin.coin_id}
            className={`coin-item ${selectedCoin === coin.coin_id ? 'active' : ''}`}
            onClick={() => onSelectCoin(coin.coin_id)}
          >
            <div className="coin-header">
              <div>
                <div className="coin-name">{coin.name}</div>
                <div className="coin-symbol">{coin.symbol}</div>
              </div>
              <div className="coin-price">{formatPrice(coin.current_price)}</div>
            </div>
            <div className="coin-header">
              <div className={`coin-change ${coin.price_change_percentage_24h >= 0 ? 'positive' : 'negative'}`}>
                {formatChange(coin.price_change_percentage_24h)}
              </div>
            </div>
          </li>
        ))}
      </ul>
    </aside>
  );
}

export default CoinList;
