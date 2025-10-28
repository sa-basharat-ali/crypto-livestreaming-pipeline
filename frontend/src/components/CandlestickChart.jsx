import { useEffect, useRef } from 'react'
import { createChart } from 'lightweight-charts'
import axios from 'axios'
import './CandlestickChart.css'

function CandlestickChart({ coinId, interval, latestPrice }) {
  const chartContainerRef = useRef(null)
  const chartRef = useRef(null)
  const candleSeriesRef = useRef(null)
  const volumeSeriesRef = useRef(null)

  // Initialize chart
  useEffect(() => {
    if (!chartContainerRef.current) return

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: '#161932' },
        textColor: '#b4b9d6',
      },
      grid: {
        vertLines: { color: '#2a2e4a' },
        horzLines: { color: '#2a2e4a' },
      },
      crosshair: {
        mode: 1,
      },
      rightPriceScale: {
        borderColor: '#2a2e4a',
      },
      timeScale: {
        borderColor: '#2a2e4a',
        timeVisible: true,
        secondsVisible: false,
      },
    })

    // Candlestick series
    const candleSeries = chart.addCandlestickSeries({
      upColor: '#26a69a',
      downColor: '#ef5350',
      borderVisible: false,
      wickUpColor: '#26a69a',
      wickDownColor: '#ef5350',
    })

    // Volume series
    const volumeSeries = chart.addHistogramSeries({
      color: '#26a69a',
      priceFormat: {
        type: 'volume',
      },
      priceScaleId: '',
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
    })

    chartRef.current = chart
    candleSeriesRef.current = candleSeries
    volumeSeriesRef.current = volumeSeries

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current && chartRef.current) {
        chartRef.current.applyOptions({
          width: chartContainerRef.current.clientWidth,
          height: chartContainerRef.current.clientHeight,
        })
      }
    }

    window.addEventListener('resize', handleResize)
    handleResize()

    return () => {
      window.removeEventListener('resize', handleResize)
      chart.remove()
    }
  }, [])

  // Fetch and update data when coin or interval changes
  useEffect(() => {
    if (!candleSeriesRef.current || !volumeSeriesRef.current) return

    const fetchData = async () => {
      try {
        const response = await axios.get(`/api/ohlc/${coinId}`, {
          params: { interval, hours: 24 }
        })

        if (response.data.candles && response.data.candles.length > 0) {
          const candles = response.data.candles

          // Set candlestick data
          candleSeriesRef.current.setData(candles)

          // Set volume data
          const volumeData = candles.map(c => ({
            time: c.time,
            value: c.volume,
            color: c.close >= c.open ? '#26a69a80' : '#ef535080'
          }))
          volumeSeriesRef.current.setData(volumeData)

          // Fit content
          chartRef.current.timeScale().fitContent()
        }
      } catch (error) {
        console.error('Error fetching OHLC data:', error)
      }
    }

    fetchData()
    const intervalId = setInterval(fetchData, 60000) // Refresh every minute

    return () => clearInterval(intervalId)
  }, [coinId, interval])

  // Update latest price in real-time
  useEffect(() => {
    if (!candleSeriesRef.current || !latestPrice) return

    // Update the last candle with latest price
    const currentTime = Math.floor(Date.now() / 1000)
    const intervalSeconds = interval * 60
    const candleTime = Math.floor(currentTime / intervalSeconds) * intervalSeconds

    candleSeriesRef.current.update({
      time: candleTime,
      close: latestPrice.price
    })
  }, [latestPrice, interval])

  return (
    <div className="chart-container">
      <div className="chart-header">
        <h3>{coinId.toUpperCase()} / USD</h3>
        {latestPrice && (
          <div className="price-info">
            <span className="price">${latestPrice.price?.toLocaleString()}</span>
            <span className={`change ${latestPrice.change_24h >= 0 ? 'positive' : 'negative'}`}>
              {latestPrice.change_24h >= 0 ? '▲' : '▼'} {Math.abs(latestPrice.change_24h).toFixed(2)}%
            </span>
          </div>
        )}
      </div>
      <div ref={chartContainerRef} className="chart" />
    </div>
  )
}

export default CandlestickChart
