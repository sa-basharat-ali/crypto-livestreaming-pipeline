"""
FastAPI Backend for Crypto Live Dashboard
Provides REST API and WebSocket for real-time crypto data
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from trino.dbapi import connect
from typing import List, Optional
import asyncio
import json
from datetime import datetime, timedelta
from pydantic import BaseModel
import os

# Timezone offset in hours (EDT = UTC-4, adjust based on your timezone)
# You can also use an environment variable: TIMEZONE_OFFSET_HOURS
TIMEZONE_OFFSET_HOURS = int(os.getenv('TIMEZONE_OFFSET_HOURS', '-4'))

app = FastAPI(title="Crypto Live API", version="1.0.0")

# CORS - Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trino connection
def get_trino_connection():
    return connect(
        host='trino',
        port=8080,
        user='admin',
        catalog='iceberg',
        schema='crypto'
    )

# Models
class CandleData(BaseModel):
    time: int  # Unix timestamp
    open: float
    high: float
    low: float
    close: float
    volume: Optional[float] = None

class CoinInfo(BaseModel):
    coin_id: str
    name: str
    symbol: str
    current_price: float
    market_cap: Optional[float]
    price_change_24h: Optional[float]
    market_cap_rank: Optional[int]

# Active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Routes
@app.get("/")
async def root():
    return {"message": "Crypto Live API", "status": "running"}

@app.get("/api/coins")
async def get_coins():
    """Get list of all available coins with latest prices"""
    conn = get_trino_connection()
    cur = conn.cursor()

    query = """
        WITH latest_prices AS (
            SELECT
                coin_id,
                name,
                symbol,
                market_cap_rank,
                current_price,
                market_cap,
                total_volume,
                price_change_percentage_24h,
                ROW_NUMBER() OVER (PARTITION BY coin_id ORDER BY ingested_at DESC) as rn
            FROM raw_prices
        )
        SELECT coin_id, name, symbol, market_cap_rank, current_price, market_cap, total_volume, price_change_percentage_24h
        FROM latest_prices
        WHERE rn = 1
        ORDER BY market_cap_rank
    """

    cur.execute(query)
    coins = []
    for row in cur.fetchall():
        coins.append({
            "coin_id": row[0],
            "name": row[1],
            "symbol": row[2],
            "rank": row[3],
            "current_price": float(row[4]) if row[4] else 0,
            "market_cap": float(row[5]) if row[5] else 0,
            "total_volume": float(row[6]) if row[6] else 0,
            "price_change_percentage_24h": float(row[7]) if row[7] else 0
        })

    cur.close()
    conn.close()
    return {"coins": coins}

@app.get("/api/candles/{coin_id}")
async def get_candles(
    coin_id: str,
    interval: str = "1m",
    limit: int = 100
):
    """Get OHLC candlestick data"""
    conn = get_trino_connection()
    cur = conn.cursor()

    # For multi-minute/hour intervals, we'll use minute-level truncation and then aggregate
    if interval == "5m":
        # Group by 5-minute buckets
        query = f"""
            WITH bucketed AS (
                SELECT
                    FLOOR(to_unixtime(ingested_at) / 300) * 300000 as time,
                    current_price,
                    total_volume,
                    ingested_at
                FROM raw_prices
                WHERE coin_id = '{coin_id}'
            )
            SELECT
                time,
                min_by(current_price, ingested_at) as open,
                max(current_price) as high,
                min(current_price) as low,
                max_by(current_price, ingested_at) as close,
                avg(total_volume) as volume
            FROM bucketed
            GROUP BY time
            ORDER BY time DESC
            LIMIT {limit}
        """
    elif interval == "15m":
        query = f"""
            WITH bucketed AS (
                SELECT
                    FLOOR(to_unixtime(ingested_at) / 900) * 900000 as time,
                    current_price,
                    total_volume,
                    ingested_at
                FROM raw_prices
                WHERE coin_id = '{coin_id}'
            )
            SELECT
                time,
                min_by(current_price, ingested_at) as open,
                max(current_price) as high,
                min(current_price) as low,
                max_by(current_price, ingested_at) as close,
                avg(total_volume) as volume
            FROM bucketed
            GROUP BY time
            ORDER BY time DESC
            LIMIT {limit}
        """
    elif interval == "4h":
        query = f"""
            WITH bucketed AS (
                SELECT
                    FLOOR(to_unixtime(ingested_at) / 14400) * 14400000 as time,
                    current_price,
                    total_volume,
                    ingested_at
                FROM raw_prices
                WHERE coin_id = '{coin_id}'
            )
            SELECT
                time,
                min_by(current_price, ingested_at) as open,
                max(current_price) as high,
                min(current_price) as low,
                max_by(current_price, ingested_at) as close,
                avg(total_volume) as volume
            FROM bucketed
            GROUP BY time
            ORDER BY time DESC
            LIMIT {limit}
        """
    else:
        # 1m, 1h, 1d - use standard date_trunc
        interval_map = {
            "1m": "minute",
            "1h": "hour",
            "1d": "day"
        }
        time_unit = interval_map.get(interval, "minute")

        query = f"""
            SELECT
                to_unixtime(date_trunc('{time_unit}', ingested_at)) * 1000 as time,
                min_by(current_price, ingested_at) as open,
                max(current_price) as high,
                min(current_price) as low,
                max_by(current_price, ingested_at) as close,
                avg(total_volume) as volume
            FROM raw_prices
            WHERE coin_id = '{coin_id}'
            GROUP BY date_trunc('{time_unit}', ingested_at)
            ORDER BY time DESC
            LIMIT {limit}
        """

    cur.execute(query)
    candles = []
    # Timezone offset in milliseconds
    tz_offset_ms = TIMEZONE_OFFSET_HOURS * 3600 * 1000

    for row in cur.fetchall():
        candles.append({
            "time": int(row[0] + tz_offset_ms) if row[0] else 0,  # Adjust to local timezone
            "open": float(row[1]) if row[1] else 0,
            "high": float(row[2]) if row[2] else 0,
            "low": float(row[3]) if row[3] else 0,
            "close": float(row[4]) if row[4] else 0,
            "volume": float(row[5]) if row[5] else 0
        })

    cur.close()
    conn.close()
    return {"candles": candles}

@app.get("/api/ticker/{coin_id}")
async def get_ticker(coin_id: str):
    """Get latest ticker data for a coin"""
    conn = get_trino_connection()
    cur = conn.cursor()

    query = f"""
        SELECT
            coin_id,
            name,
            symbol,
            current_price,
            market_cap,
            price_change_percentage_24h,
            market_cap_rank,
            high_24h,
            low_24h,
            total_volume
        FROM raw_prices
        WHERE coin_id = '{coin_id}'
        ORDER BY ingested_at DESC
        LIMIT 1
    """

    cur.execute(query)
    row = cur.fetchone()

    if row:
        ticker = {
            "coin_id": row[0],
            "name": row[1],
            "symbol": row[2],
            "price": float(row[3]) if row[3] else 0,
            "market_cap": float(row[4]) if row[4] else 0,
            "change_24h": float(row[5]) if row[5] else 0,
            "rank": row[6],
            "high_24h": float(row[7]) if row[7] else 0,
            "low_24h": float(row[8]) if row[8] else 0,
            "volume": float(row[9]) if row[9] else 0
        }
    else:
        ticker = None

    cur.close()
    conn.close()
    return ticker

@app.websocket("/ws/live/{coin_id}")
async def websocket_endpoint(websocket: WebSocket, coin_id: str):
    """WebSocket for live price updates"""
    await manager.connect(websocket)

    try:
        while True:
            # Query latest price every 2 seconds
            conn = get_trino_connection()
            cur = conn.cursor()

            query = f"""
                SELECT
                    to_unixtime(ingested_at) * 1000 as time,
                    current_price,
                    total_volume
                FROM raw_prices
                WHERE coin_id = '{coin_id}'
                ORDER BY ingested_at DESC
                LIMIT 1
            """

            cur.execute(query)
            row = cur.fetchone()

            if row:
                tz_offset_ms = TIMEZONE_OFFSET_HOURS * 3600 * 1000
                data = {
                    "coin_id": coin_id,
                    "time": int(row[0] + tz_offset_ms) if row[0] else 0,  # Adjust to local timezone
                    "price": float(row[1]) if row[1] else 0,
                    "volume": float(row[2]) if row[2] else 0
                }
                await websocket.send_json(data)

            cur.close()
            conn.close()

            await asyncio.sleep(2)

    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
