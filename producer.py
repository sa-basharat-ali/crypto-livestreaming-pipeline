"""
Simple Kafka Producer for Crypto Data
Fetches from CoinGecko and streams to Kafka
"""
import json
import time
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from kafka import KafkaProducer


# Configuration
import os
API_KEY = "CG-J6yACNeZuh6y2wXEqS3K1GEu"
API_URL = "https://api.coingecko.com/api/v3"
KAFKA_TOPIC = "crypto.raw"
KAFKA_SERVERS = os.getenv("KAFKA_SERVERS", "localhost:9092")


def fetch_crypto_data(limit=10):
    """Fetch crypto data from CoinGecko API."""
    endpoint = f"{API_URL}/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": limit,
        "page": 1,
        "sparkline": "false",
    }

    # Build URL with parameters
    url = f"{endpoint}?{urllib.parse.urlencode(params)}"

    # Create request with API key header
    req = urllib.request.Request(url)
    req.add_header("x-cg-demo-api-key", API_KEY)

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode())

            # Add timestamp
            timestamp = datetime.now(timezone.utc).isoformat()
            for record in data:
                record["fetched_at"] = timestamp

            print(f"✓ Fetched {len(data)} cryptocurrencies")
            return data

    except Exception as e:
        print(f"✗ Error fetching data: {e}")
        return None


def create_producer():
    """Create Kafka producer."""
    return KafkaProducer(
        bootstrap_servers=KAFKA_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode('utf-8'),
        key_serializer=lambda k: k.encode('utf-8') if k else None
    )


def send_to_kafka(producer, data):
    """Send data to Kafka topic."""
    count = 0
    for record in data:
        key = record['id']  # Use coin ID as key

        # Send to Kafka
        producer.send(KAFKA_TOPIC, key=key, value=record)
        count += 1
        print(f"  → Sent: {record['name']} @ ${record['current_price']:,.2f}")

    producer.flush()
    return count


def main():
    """Main function - fetch and produce data."""
    print("=" * 60)
    print("Crypto Kafka Producer")
    print("=" * 60)

    # Fetch data
    print("\n1. Fetching data from CoinGecko...")
    data = fetch_crypto_data(limit=5)

    if not data:
        print("Failed to fetch data. Exiting.")
        return

    # Create producer
    print("\n2. Connecting to Kafka...")
    try:
        producer = create_producer()
        print("✓ Connected to Kafka")
    except Exception as e:
        print(f"✗ Failed to connect to Kafka: {e}")
        print("\nMake sure Kafka is running: docker-compose up -d")
        return

    # Send to Kafka
    print(f"\n3. Sending to Kafka topic '{KAFKA_TOPIC}'...")
    count = send_to_kafka(producer, data)

    # Close producer
    producer.close()

    print("\n" + "=" * 60)
    print(f"✓ Successfully sent {count} messages to Kafka!")
    print("=" * 60)


def continuous_mode(interval=60):
    """Run producer continuously."""
    print("=" * 60)
    print("Crypto Kafka Producer - CONTINUOUS MODE")
    print(f"Interval: {interval} seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    # Wait for Kafka to be ready
    producer = None
    retries = 0
    max_retries = 10

    while producer is None and retries < max_retries:
        try:
            print(f"\nAttempt {retries + 1}/{max_retries}: Connecting to Kafka...")
            producer = create_producer()
            print("✓ Connected to Kafka!")
        except Exception as e:
            retries += 1
            print(f"✗ Connection failed: {e}")
            if retries < max_retries:
                wait_time = 10
                print(f"Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
            else:
                print("Max retries reached. Exiting.")
                return

    iteration = 0

    try:
        while True:
            iteration += 1
            print(f"\n--- Iteration {iteration} ---")

            data = fetch_crypto_data(limit=5)
            if data:
                count = send_to_kafka(producer, data)
                print(f"✓ Sent {count} messages")

            print(f"Waiting {interval} seconds...")
            time.sleep(interval)

    except KeyboardInterrupt:
        print("\n\nStopping producer...")

    finally:
        producer.close()
        print("Producer closed.")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        interval = int(sys.argv[2]) if len(sys.argv) > 2 else 60
        continuous_mode(interval)
    else:
        main()
