"""
Quick script to check how many messages are in Kafka
"""
from kafka import KafkaConsumer
import json

KAFKA_TOPIC = "crypto.raw"
KAFKA_SERVERS = "localhost:9092"

# Create consumer
consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=KAFKA_SERVERS,
    auto_offset_reset='earliest',
    value_deserializer=lambda v: json.loads(v.decode('utf-8')),
    consumer_timeout_ms=3000
)

# Count messages
messages = []
for message in consumer:
    messages.append(message.value)

consumer.close()

# Display summary
print(f"\n{'='*60}")
print(f"Kafka Topic: {KAFKA_TOPIC}")
print(f"{'='*60}")
print(f"Total messages stored: {len(messages)}")
print(f"{'='*60}\n")

if messages:
    # Group by coin
    coins = {}
    for msg in messages:
        coin = msg['name']
        if coin not in coins:
            coins[coin] = []
        coins[coin].append(msg)

    print("Messages per cryptocurrency:")
    for coin, msgs in coins.items():
        print(f"  {coin}: {len(msgs)} messages")

    print(f"\nFirst fetch: {messages[0]['fetched_at']}")
    print(f"Last fetch:  {messages[-1]['fetched_at']}")
else:
    print("No messages in Kafka yet. Run producer.py first!")
