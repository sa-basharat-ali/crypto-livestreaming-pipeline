"""
Simple Kafka Consumer for Crypto Data
Reads crypto data from Kafka topic
"""
import json
from kafka import KafkaConsumer


# Configuration
KAFKA_TOPIC = "crypto.raw"
KAFKA_SERVERS = "localhost:9092"
GROUP_ID = "crypto-consumer-group"


def create_consumer(from_beginning=False):
    """Create Kafka consumer."""
    auto_offset = 'earliest' if from_beginning else 'latest'

    return KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_SERVERS,
        group_id=GROUP_ID,
        auto_offset_reset=auto_offset,
        enable_auto_commit=True,
        value_deserializer=lambda v: json.loads(v.decode('utf-8')),
        key_deserializer=lambda k: k.decode('utf-8') if k else None,
        consumer_timeout_ms=5000  # Wait 5 seconds for messages
    )


def display_message(key, value):
    """Display a message in a nice format."""
    print(f"\n{'=' * 60}")
    print(f"Coin: {value.get('name')} ({value.get('symbol', '').upper()})")
    print(f"{'=' * 60}")
    print(f"  Price:        ${value.get('current_price', 0):,.2f}")
    print(f"  Market Cap:   ${value.get('market_cap', 0):,.0f}")
    print(f"  24h Change:   {value.get('price_change_percentage_24h', 0):+.2f}%")
    print(f"  24h High:     ${value.get('high_24h', 0):,.2f}")
    print(f"  24h Low:      ${value.get('low_24h', 0):,.2f}")
    print(f"  Volume:       ${value.get('total_volume', 0):,.0f}")
    print(f"  Rank:         #{value.get('market_cap_rank', 'N/A')}")
    print(f"  Fetched At:   {value.get('fetched_at')}")
    print(f"{'=' * 60}")


def main(max_messages=None, from_beginning=False):
    """Main function - consume messages."""
    print("=" * 60)
    print("Crypto Kafka Consumer")
    print("=" * 60)
    print(f"Topic: {KAFKA_TOPIC}")
    print(f"Group: {GROUP_ID}")
    print(f"Reading from: {'beginning' if from_beginning else 'latest'}")
    print("=" * 60)

    try:
        consumer = create_consumer(from_beginning)
        print("✓ Connected to Kafka")
    except Exception as e:
        print(f"✗ Failed to connect to Kafka: {e}")
        print("\nMake sure Kafka is running: docker-compose up -d")
        return

    print("\nWaiting for messages...\n")

    count = 0
    try:
        for message in consumer:
            display_message(message.key, message.value)
            count += 1

            if max_messages and count >= max_messages:
                print(f"\n✓ Reached max messages: {max_messages}")
                break

    except KeyboardInterrupt:
        print("\n\nStopping consumer...")

    finally:
        consumer.close()
        print(f"\nTotal messages consumed: {count}")


def continuous_mode(from_beginning=False):
    """Consume messages continuously."""
    print("=" * 60)
    print("Crypto Kafka Consumer - CONTINUOUS MODE")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    consumer = create_consumer(from_beginning)
    print("✓ Connected to Kafka\n")
    print("Waiting for messages...\n")

    count = 0
    try:
        for message in consumer:
            display_message(message.key, message.value)
            count += 1

    except KeyboardInterrupt:
        print("\n\nStopping consumer...")

    finally:
        consumer.close()
        print(f"\nTotal messages consumed: {count}")


if __name__ == "__main__":
    import sys

    # Parse arguments
    continuous = "--continuous" in sys.argv
    from_beginning = "--from-beginning" in sys.argv

    max_messages = None
    for i, arg in enumerate(sys.argv):
        if arg == "--max" and i + 1 < len(sys.argv):
            max_messages = int(sys.argv[i + 1])

    if continuous:
        continuous_mode(from_beginning)
    else:
        main(max_messages, from_beginning)
