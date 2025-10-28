#!/usr/bin/env python3
"""
Kafka to Iceberg Writer
Consumes crypto data from Kafka and writes to Iceberg tables
"""

import json
import time
import os
from datetime import datetime, timezone
from confluent_kafka import Consumer, KafkaError
from pyiceberg.catalog import load_catalog
import pyarrow as pa


class IcebergWriter:
    def __init__(self, kafka_servers=None, iceberg_uri=None):
        """Initialize Kafka consumer and Iceberg catalog"""
        self.kafka_servers = kafka_servers or os.getenv('KAFKA_SERVERS', 'localhost:9092')
        self.iceberg_uri = iceberg_uri or os.getenv('ICEBERG_URI', 'http://localhost:8181')
        self.consumer = None
        self.catalog = None
        self.table = None

    def setup_kafka(self):
        """Setup Kafka consumer"""
        print("🔌 Connecting to Kafka...")

        config = {
            'bootstrap.servers': self.kafka_servers,
            'group.id': 'iceberg-writer',
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': True,
            'session.timeout.ms': 30000,
            'max.poll.interval.ms': 300000,
        }

        self.consumer = Consumer(config)
        self.consumer.subscribe(['crypto.raw'])

        print("✅ Connected to Kafka")
        print(f"📋 Subscribed to topics: crypto.raw")

    def setup_iceberg(self):
        """Setup Iceberg catalog and table"""
        print("🧊 Connecting to Iceberg...")

        # Configure catalog
        self.catalog = load_catalog(
            "default",
            **{
                "uri": self.iceberg_uri,
                "s3.endpoint": os.getenv('S3_ENDPOINT', 'http://localhost:9000'),
                "s3.access-key-id": os.getenv('S3_ACCESS_KEY', 'admin'),
                "s3.secret-access-key": os.getenv('S3_SECRET_KEY', 'password123'),
                "s3.path-style-access": "true"
            }
        )

        # Create namespace if doesn't exist
        try:
            self.catalog.create_namespace("crypto")
            print("✅ Created namespace 'crypto'")
        except Exception:
            print("ℹ️  Namespace 'crypto' already exists")

        # Define schema for crypto prices
        schema = pa.schema([
            pa.field("coin_id", pa.string(), nullable=False),
            pa.field("name", pa.string(), nullable=False),
            pa.field("symbol", pa.string(), nullable=False),
            pa.field("current_price", pa.float64(), nullable=False),
            pa.field("market_cap", pa.float64(), nullable=True),
            pa.field("total_volume", pa.float64(), nullable=True),
            pa.field("price_change_percentage_24h", pa.float64(), nullable=True),
            pa.field("high_24h", pa.float64(), nullable=True),
            pa.field("low_24h", pa.float64(), nullable=True),
            pa.field("market_cap_rank", pa.int32(), nullable=True),
            pa.field("fetched_at", pa.timestamp('us'), nullable=False),
            pa.field("ingested_at", pa.timestamp('us'), nullable=False),
        ])

        # Create or load table
        table_name = "crypto.raw_prices"
        try:
            self.table = self.catalog.create_table(table_name, schema=schema)
            print(f"✅ Created table '{table_name}'")
        except Exception:
            self.table = self.catalog.load_table(table_name)
            print(f"ℹ️  Loaded existing table '{table_name}'")

    def transform_message(self, data):
        """Transform Kafka message to Iceberg row format"""
        # Parse timestamp
        fetched_at = datetime.fromisoformat(data['fetched_at'].replace('Z', '+00:00'))
        ingested_at = datetime.now(timezone.utc)

        return {
            'coin_id': data.get('id', ''),
            'name': data.get('name', ''),
            'symbol': data.get('symbol', ''),
            'current_price': float(data.get('current_price', 0)),
            'market_cap': float(data.get('market_cap', 0)) if data.get('market_cap') else None,
            'total_volume': float(data.get('total_volume', 0)) if data.get('total_volume') else None,
            'price_change_percentage_24h': float(data.get('price_change_percentage_24h', 0)) if data.get('price_change_percentage_24h') else None,
            'high_24h': float(data.get('high_24h', 0)) if data.get('high_24h') else None,
            'low_24h': float(data.get('low_24h', 0)) if data.get('low_24h') else None,
            'market_cap_rank': int(data.get('market_cap_rank', 0)) if data.get('market_cap_rank') else None,
            'fetched_at': fetched_at,
            'ingested_at': ingested_at,
        }

    def write_batch(self, records):
        """Write batch of records to Iceberg"""
        if not records:
            return

        # Define explicit schema to match Iceberg table
        arrow_schema = pa.schema([
            pa.field("coin_id", pa.string(), nullable=False),
            pa.field("name", pa.string(), nullable=False),
            pa.field("symbol", pa.string(), nullable=False),
            pa.field("current_price", pa.float64(), nullable=False),
            pa.field("market_cap", pa.float64(), nullable=True),
            pa.field("total_volume", pa.float64(), nullable=True),
            pa.field("price_change_percentage_24h", pa.float64(), nullable=True),
            pa.field("high_24h", pa.float64(), nullable=True),
            pa.field("low_24h", pa.float64(), nullable=True),
            pa.field("market_cap_rank", pa.int32(), nullable=True),
            pa.field("fetched_at", pa.timestamp('us'), nullable=False),
            pa.field("ingested_at", pa.timestamp('us'), nullable=False),
        ])

        # Convert to PyArrow table with explicit schema
        arrow_table = pa.Table.from_pylist(records, schema=arrow_schema)
        self.table.append(arrow_table)
        print(f"✅ Wrote {len(records)} records to Iceberg")

    def run(self, batch_size=10, batch_timeout=30):
        """
        Consume from Kafka and write to Iceberg in batches

        Args:
            batch_size: Number of records per batch
            batch_timeout: Max seconds to wait for batch to fill
        """
        print("🚀 Starting Iceberg writer...")
        self.setup_kafka()
        self.setup_iceberg()

        print(f"📊 Writing to table: crypto.raw_prices")
        print(f"⚙️  Batch size: {batch_size}, Timeout: {batch_timeout}s")
        print("👂 Listening for messages...\n")

        batch = []
        last_write = time.time()
        message_count = 0

        try:
            while True:
                # Poll for messages (timeout in seconds)
                msg = self.consumer.poll(timeout=1.0)

                if msg is None:
                    # No message, check if batch timeout reached
                    if batch and (time.time() - last_write) >= batch_timeout:
                        print(f"⏱️  Batch timeout reached, writing {len(batch)} records")
                        self.write_batch(batch)
                        batch = []
                        last_write = time.time()
                    continue

                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        print(f"❌ Consumer error: {msg.error()}")
                        continue

                # Parse message
                try:
                    data = json.loads(msg.value().decode('utf-8'))
                    record = self.transform_message(data)
                    batch.append(record)
                    message_count += 1

                    coin = record['coin_id']
                    price = record['current_price']
                    print(f"📨 [{message_count}] Received: {coin} @ ${price:,.2f}")

                    # Write batch if full or timeout reached
                    if len(batch) >= batch_size or (time.time() - last_write) >= batch_timeout:
                        self.write_batch(batch)
                        batch = []
                        last_write = time.time()
                        print(f"📊 Total messages processed: {message_count}\n")

                except Exception as e:
                    print(f"❌ Error processing message: {e}")
                    continue

        except KeyboardInterrupt:
            print("\n⚠️  Stopping writer...")
        finally:
            # Write remaining records
            if batch:
                self.write_batch(batch)
            if self.consumer:
                self.consumer.close()
            print(f"✅ Total messages processed: {message_count}")
            print("👋 Goodbye!")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Write Kafka crypto data to Iceberg')
    parser.add_argument('--batch-size', type=int, default=10, help='Batch size for writes')
    parser.add_argument('--batch-timeout', type=int, default=30, help='Batch timeout in seconds')

    args = parser.parse_args()

    # IcebergWriter will use KAFKA_SERVERS env var by default
    writer = IcebergWriter()
    writer.run(batch_size=args.batch_size, batch_timeout=args.batch_timeout)


if __name__ == '__main__':
    main()
