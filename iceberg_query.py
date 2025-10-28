#!/usr/bin/env python3
"""
Query Iceberg Tables
Read and analyze crypto data from Iceberg tables
"""

from pyiceberg.catalog import load_catalog
import pandas as pd
from datetime import datetime, timedelta

class IcebergQuery:
    def __init__(self):
        """Initialize Iceberg catalog"""
        self.catalog = None
        self.table = None

    def connect(self):
        """Connect to Iceberg catalog"""
        print("🧊 Connecting to Iceberg...")

        self.catalog = load_catalog(
            "default",
            **{
                "uri": "http://localhost:8181",
                "s3.endpoint": "http://localhost:9000",
                "s3.access-key-id": "admin",
                "s3.secret-access-key": "password123",
                "s3.path-style-access": "true"
            }
        )

        self.table = self.catalog.load_table("crypto.raw_prices")
        print("✅ Connected to table: crypto.raw_prices\n")

    def get_latest_prices(self, limit=10):
        """Get latest prices for each coin"""
        print(f"📊 Latest {limit} price records:\n")

        # Scan table
        scan = self.table.scan(limit=limit)
        df = scan.to_pandas()

        if df.empty:
            print("❌ No data found in table")
            return None

        # Sort by ingested_at
        df = df.sort_values('ingested_at', ascending=False)

        # Display
        for _, row in df.iterrows():
            print(f"🪙 {row['name']} ({row['symbol'].upper()})")
            print(f"   Price: ${row['current_price']:,.2f}")
            print(f"   24h Change: {row['price_change_percentage_24h']:.2f}%")
            print(f"   Fetched: {row['fetched_at']}")
            print()

        return df

    def get_coin_history(self, coin_id='bitcoin', hours=24):
        """Get price history for a specific coin"""
        print(f"📈 Price history for {coin_id} (last {hours} hours):\n")

        # Calculate time range
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)

        # Scan with filter
        scan = self.table.scan()
        df = scan.to_pandas()

        if df.empty:
            print("❌ No data found")
            return None

        # Filter
        df = df[df['coin_id'] == coin_id]
        df = df[df['fetched_at'] >= cutoff_time]
        df = df.sort_values('fetched_at')

        if df.empty:
            print(f"❌ No data found for {coin_id}")
            return None

        print(f"Found {len(df)} records\n")

        # Display summary
        print(f"Time Range: {df['fetched_at'].min()} to {df['fetched_at'].max()}")
        print(f"Price Range: ${df['current_price'].min():,.2f} - ${df['current_price'].max():,.2f}")
        print(f"Average Price: ${df['current_price'].mean():,.2f}")
        print()

        return df

    def get_all_coins_latest(self):
        """Get latest price for each coin"""
        print("💰 Latest prices for all coins:\n")

        scan = self.table.scan()
        df = scan.to_pandas()

        if df.empty:
            print("❌ No data found")
            return None

        # Get latest record per coin
        latest = df.sort_values('ingested_at', ascending=False).groupby('coin_id').first().reset_index()

        # Sort by market cap rank
        latest = latest.sort_values('market_cap_rank')

        for _, row in latest.iterrows():
            change = row['price_change_percentage_24h']
            indicator = "🔴" if change < 0 else "🟢"

            print(f"{indicator} {row['name']:12} ${row['current_price']:>12,.2f}  {change:>6.2f}%")

        return latest

    def get_statistics(self):
        """Get overall statistics"""
        print("📊 Table Statistics:\n")

        scan = self.table.scan()
        df = scan.to_pandas()

        if df.empty:
            print("❌ No data found")
            return None

        print(f"Total Records: {len(df)}")
        print(f"Unique Coins: {df['coin_id'].nunique()}")
        print(f"Time Range: {df['fetched_at'].min()} to {df['fetched_at'].max()}")
        print(f"Data Points per Coin: {len(df) // df['coin_id'].nunique()}")
        print()

        return df

    def calculate_ohlc(self, coin_id='bitcoin', interval_minutes=60):
        """
        Calculate OHLC (Open, High, Low, Close) candles
        Perfect for candlestick charts!
        """
        print(f"🕯️  Calculating OHLC candles for {coin_id} ({interval_minutes}min intervals):\n")

        scan = self.table.scan()
        df = scan.to_pandas()

        if df.empty:
            print("❌ No data found")
            return None

        # Filter coin
        df = df[df['coin_id'] == coin_id].copy()

        if df.empty:
            print(f"❌ No data for {coin_id}")
            return None

        # Set timestamp as index
        df['fetched_at'] = pd.to_datetime(df['fetched_at'])
        df = df.set_index('fetched_at').sort_index()

        # Resample to intervals
        ohlc = df['current_price'].resample(f'{interval_minutes}T').ohlc()
        volume = df['total_volume'].resample(f'{interval_minutes}T').mean()

        # Combine
        candles = pd.concat([ohlc, volume], axis=1)
        candles.columns = ['open', 'high', 'low', 'close', 'volume']

        # Remove empty rows
        candles = candles.dropna()

        print(f"Generated {len(candles)} candles\n")
        print(candles.tail(10))
        print()

        return candles

def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Query Iceberg crypto data')
    parser.add_argument('--action', default='latest',
                       choices=['latest', 'history', 'all', 'stats', 'ohlc'],
                       help='Query action')
    parser.add_argument('--coin', default='bitcoin', help='Coin ID for history/ohlc')
    parser.add_argument('--hours', type=int, default=24, help='Hours of history')
    parser.add_argument('--interval', type=int, default=60, help='OHLC interval in minutes')
    parser.add_argument('--limit', type=int, default=10, help='Result limit')

    args = parser.parse_args()

    query = IcebergQuery()
    query.connect()

    if args.action == 'latest':
        query.get_latest_prices(limit=args.limit)
    elif args.action == 'history':
        query.get_coin_history(coin_id=args.coin, hours=args.hours)
    elif args.action == 'all':
        query.get_all_coins_latest()
    elif args.action == 'stats':
        query.get_statistics()
    elif args.action == 'ohlc':
        query.calculate_ohlc(coin_id=args.coin, interval_minutes=args.interval)

if __name__ == '__main__':
    main()
