import React, { useEffect, useRef } from 'react';
import { createChart } from 'lightweight-charts';
import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function CandlestickChart({ coinId, interval }) {
  const chartContainerRef = useRef();
  const chartRef = useRef();
  const candlestickSeriesRef = useRef();
  const volumeSeriesRef = useRef();

  // Initialize chart
  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: chartContainerRef.current.clientHeight,
      layout: {
        background: { color: '#161a1e' },
        textColor: '#787b86',
        fontSize: 11,
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      },
      grid: {
        vertLines: {
          color: '#1f2937',
          style: 0,
          visible: true,
        },
        horzLines: {
          color: '#1f2937',
          style: 0,
          visible: true,
        },
      },
      crosshair: {
        mode: 1,
        vertLine: {
          width: 1,
          color: '#4b5563',
          style: 0,
          labelBackgroundColor: '#363c4e',
        },
        horzLine: {
          width: 1,
          color: '#4b5563',
          style: 0,
          labelBackgroundColor: '#363c4e',
        },
      },
      rightPriceScale: {
        borderColor: '#2a2e39',
        scaleMargins: {
          top: 0.05,
          bottom: 0.25,
        },
        borderVisible: false,
        visible: true,
      },
      leftPriceScale: {
        visible: false,
      },
      timeScale: {
        borderColor: '#2a2e39',
        timeVisible: true,
        secondsVisible: false,
        borderVisible: false,
        rightOffset: 12,
        barSpacing: 12,
        minBarSpacing: 4,
        fixLeftEdge: false,
        fixRightEdge: false,
      },
      handleScroll: {
        mouseWheel: true,
        pressedMouseMove: true,
        horzTouchDrag: true,
        vertTouchDrag: true,
      },
      handleScale: {
        axisPressedMouseMove: true,
        mouseWheel: true,
        pinch: true,
      },
    });

    const candlestickSeries = chart.addCandlestickSeries({
      upColor: '#22c55e',
      downColor: '#ef4444',
      borderVisible: false,
      wickUpColor: '#22c55e',
      wickDownColor: '#ef4444',
      priceFormat: {
        type: 'price',
        precision: 2,
        minMove: 0.01,
      },
    });

    const volumeSeries = chart.addHistogramSeries({
      color: '#26a69a',
      priceFormat: {
        type: 'volume',
      },
      priceScaleId: 'volume',
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
      lastValueVisible: false,
      priceLineVisible: false,
    });

    chartRef.current = chart;
    candlestickSeriesRef.current = candlestickSeries;
    volumeSeriesRef.current = volumeSeries;

    // Handle resize
    const handleResize = () => {
      chart.applyOptions({
        width: chartContainerRef.current.clientWidth,
        height: chartContainerRef.current.clientHeight,
      });
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, []);

  // Fetch candle data with auto-refresh
  useEffect(() => {
    if (!coinId || !candlestickSeriesRef.current || !volumeSeriesRef.current) return;

    const fetchCandles = async () => {
      try {
        const response = await axios.get(`${API_BASE}/api/candles/${coinId}`, {
          params: { interval, limit: 100 }
        });

        const candles = response.data.candles.reverse();

        const candleData = candles.map(c => ({
          time: c.time / 1000,
          open: c.open,
          high: c.high,
          low: c.low,
          close: c.close,
        }));

        const volumeData = candles.map(c => ({
          time: c.time / 1000,
          value: c.volume,
          color: c.close >= c.open ? 'rgba(34, 197, 94, 0.3)' : 'rgba(239, 68, 68, 0.3)',
        }));

        candlestickSeriesRef.current.setData(candleData);
        volumeSeriesRef.current.setData(volumeData);

        // Fit content to show all data nicely
        if (chartRef.current) {
          chartRef.current.timeScale().fitContent();
        }
      } catch (error) {
        console.error('Error fetching candles:', error);
      }
    };

    // Initial fetch
    fetchCandles();

    // Auto-refresh every 5 seconds for live updates
    const refreshInterval = setInterval(fetchCandles, 5000);

    return () => clearInterval(refreshInterval);
  }, [coinId, interval]);

  return (
    <div ref={chartContainerRef} style={{ width: '100%', height: '100%' }}>
      {!chartRef.current && <div className="loading">Loading chart...</div>}
    </div>
  );
}

export default CandlestickChart;
