#!/usr/bin/env python3
"""
FastAPI Backend for Crypto Chart Dashboard
Provides OHLC data and real-time price updates
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pyiceberg.catalog import load_catalog
import pandas as pd
from datetime import datetime, timedelta
import json
import asyncio
from kafka import KafkaConsumer
from typing import List
import threading

app = FastAPI(title="Crypto Chart API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Iceberg catalog connection
def get_catalog():
    """Get Iceberg catalog connection"""
    return load_catalog(
        "default",
        **{
            "uri": "http://localhost:8181",
            "s3.endpoint": "http://localhost:9000",
            "s3.access-key-id": "admin",
            "s3.secret-access-key": "password123",
            "s3.path-style-access": "true"
        }
    )

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Kafka consumer for live updates (runs in background)
latest_prices = {}

def kafka_listener():
    """Background thread to listen to Kafka and update latest prices"""
    consumer = KafkaConsumer(
        'crypto.raw',
        bootstrap_servers='localhost:9092',
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        auto_offset_reset='latest',
        enable_auto_commit=True,
        group_id='web-ui-listener'
    )

    for message in consumer:
        data = message.value
        coin_id = data.get('id')
        if coin_id:
            latest_prices[coin_id] = {
                'coin_id': coin_id,
                'name': data.get('name'),
                'symbol': data.get('symbol'),
                'price': data.get('current_price'),
                'change_24h': data.get('price_change_percentage_24h'),
                'high_24h': data.get('high_24h'),
                'low_24h': data.get('low_24h'),
                'market_cap': data.get('market_cap'),
                'timestamp': data.get('fetched_at')
            }

# Start Kafka listener in background
kafka_thread = threading.Thread(target=kafka_listener, daemon=True)
kafka_thread.start()

@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "message": "Crypto Chart API",
        "version": "1.0.0"
    }

@app.get("/api/coins")
async def get_coins():
    """Get list of available coins"""
    try:
        catalog = get_catalog()
        table = catalog.load_table("crypto.raw_prices")
        scan = table.scan()
        df = scan.to_pandas()

        if df.empty:
            return {"coins": []}

        # Get unique coins
        coins = df.groupby('coin_id').agg({
            'name': 'first',
            'symbol': 'first'
        }).reset_index()

        return {
            "coins": coins.to_dict(orient='records')
        }
    except Exception as e:
        return {"error": str(e), "coins": []}

@app.get("/api/latest")
async def get_latest_prices():
    """Get latest prices for all coins"""
    if not latest_prices:
        # Fallback to Iceberg if Kafka hasn't received data yet
        try:
            catalog = get_catalog()
            table = catalog.load_table("crypto.raw_prices")
            scan = table.scan()
            df = scan.to_pandas()

            if not df.empty:
                latest = df.sort_values('ingested_at', ascending=False).groupby('coin_id').first().reset_index()
                return {
                    "prices": latest[['coin_id', 'name', 'symbol', 'current_price',
                                     'price_change_percentage_24h', 'high_24h', 'low_24h',
                                     'market_cap']].to_dict(orient='records')
                }
        except:
            pass

    return {"prices": list(latest_prices.values())}

@app.get("/api/ohlc/{coin_id}")
async def get_ohlc(coin_id: str, interval: int = 60, hours: int = 24):
    """
    Get OHLC candlestick data for a coin

    Args:
        coin_id: Coin identifier (e.g., 'bitcoin')
        interval: Candle interval in minutes (default: 60)
        hours: How many hours of history (default: 24)
    """
    try:
        catalog = get_catalog()
        table = catalog.load_table("crypto.raw_prices")
        scan = table.scan()
        df = scan.to_pandas()

        if df.empty:
            return {"error": "No data available", "candles": []}

        # Filter by coin and time range
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        df = df[df['coin_id'] == coin_id].copy()
        df = df[df['fetched_at'] >= cutoff]

        if df.empty:
            return {"error": f"No data for {coin_id}", "candles": []}

        # Sort and set index
        df['fetched_at'] = pd.to_datetime(df['fetched_at'])
        df = df.set_index('fetched_at').sort_index()

        # Calculate OHLC
        ohlc = df['current_price'].resample(f'{interval}T').ohlc()
        volume = df['total_volume'].resample(f'{interval}T').mean()

        # Combine
        candles = pd.concat([ohlc, volume], axis=1)
        candles.columns = ['open', 'high', 'low', 'close', 'volume']
        candles = candles.dropna()

        # Convert to format for charting library
        result = []
        for timestamp, row in candles.iterrows():
            result.append({
                'time': int(timestamp.timestamp()),
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': float(row['volume']) if pd.notna(row['volume']) else 0
            })

        return {
            "coin_id": coin_id,
            "interval": interval,
            "candles": result
        }

    except Exception as e:
        return {"error": str(e), "candles": []}

@app.get("/api/history/{coin_id}")
async def get_history(coin_id: str, hours: int = 24):
    """Get price history for a coin"""
    try:
        catalog = get_catalog()
        table = catalog.load_table("crypto.raw_prices")
        scan = table.scan()
        df = scan.to_pandas()

        if df.empty:
            return {"error": "No data available", "history": []}

        cutoff = datetime.utcnow() - timedelta(hours=hours)
        df = df[df['coin_id'] == coin_id]
        df = df[df['fetched_at'] >= cutoff]
        df = df.sort_values('fetched_at')

        if df.empty:
            return {"error": f"No data for {coin_id}", "history": []}

        history = []
        for _, row in df.iterrows():
            history.append({
                'time': int(pd.to_datetime(row['fetched_at']).timestamp()),
                'price': float(row['current_price'])
            })

        return {
            "coin_id": coin_id,
            "history": history
        }

    except Exception as e:
        return {"error": str(e), "history": []}

@app.get("/api/stats")
async def get_stats():
    """Get overall statistics"""
    try:
        catalog = get_catalog()
        table = catalog.load_table("crypto.raw_prices")
        scan = table.scan()
        df = scan.to_pandas()

        if df.empty:
            return {"error": "No data available"}

        return {
            "total_records": len(df),
            "unique_coins": int(df['coin_id'].nunique()),
            "time_range": {
                "start": str(df['fetched_at'].min()),
                "end": str(df['fetched_at'].max())
            },
            "records_per_coin": int(len(df) / df['coin_id'].nunique())
        }

    except Exception as e:
        return {"error": str(e)}

@app.websocket("/ws/prices")
async def websocket_prices(websocket: WebSocket):
    """WebSocket endpoint for real-time price updates"""
    await manager.connect(websocket)
    try:
        last_sent = {}
        while True:
            # Send updates if prices changed
            for coin_id, price_data in latest_prices.items():
                if coin_id not in last_sent or last_sent[coin_id] != price_data['timestamp']:
                    await websocket.send_json(price_data)
                    last_sent[coin_id] = price_data['timestamp']

            await asyncio.sleep(1)  # Check every second

    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Crypto Chart API...")
    print("📊 API: http://localhost:8000")
    print("📝 Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
