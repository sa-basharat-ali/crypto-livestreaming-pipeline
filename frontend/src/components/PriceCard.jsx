import './PriceCard.css'

function PriceCard({ coin, isSelected, onClick }) {
  const isPositive = coin.change_24h >= 0

  return (
    <div
      className={`price-card ${isSelected ? 'selected' : ''}`}
      onClick={onClick}
    >
      <div className="coin-header">
        <h4>{coin.name || coin.coin_id}</h4>
        <span className="symbol">{coin.symbol?.toUpperCase()}</span>
      </div>

      <div className="price-value">
        ${coin.price?.toLocaleString(undefined, {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2
        })}
      </div>

      <div className={`change ${isPositive ? 'positive' : 'negative'}`}>
        <span>{isPositive ? '▲' : '▼'}</span>
        <span>{Math.abs(coin.change_24h || 0).toFixed(2)}%</span>
      </div>

      {coin.high_24h && coin.low_24h && (
        <div className="price-range">
          <div className="range-label">24h Range</div>
          <div className="range-values">
            <span className="low">${coin.low_24h?.toLocaleString()}</span>
            <span className="separator">-</span>
            <span className="high">${coin.high_24h?.toLocaleString()}</span>
          </div>
        </div>
      )}
    </div>
  )
}

export default PriceCard
