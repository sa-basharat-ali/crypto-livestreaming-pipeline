# 🎓 Crypto Data Warehouse - Complete Learning Guide

## 📍 Current Stage: Phase 2 Complete ✅

You have a **working automated streaming pipeline** that fetches cryptocurrency data every 60 seconds.

---

## 📁 Project Structure (Clean)

```
crypto-dwh-project/
├── docker-compose.yml          # Infrastructure setup
├── Dockerfile.producer         # Producer container config
├── producer.py                 # Auto-fetches crypto data
├── consumer.py                 # Reads data from Kafka
├── check_messages.py           # Count messages in Kafka
├── kafka_streaming.ipynb       # Interactive tutorial
├── requirements.txt            # Python dependencies
├── README.md                   # Quick reference
└── SETUP_COMPLETE.md          # Setup guide
```

---

## 🎯 What Each File Does

### **1. docker-compose.yml** (Infrastructure)
**Purpose:** Defines and runs all services

**Services Running:**
- **Zookeeper** - Coordinates Kafka (required for Kafka to work)
- **Kafka** - Message broker (streams and stores messages temporarily)
- **Kafka UI** - Web interface to see your data
- **Producer** - Auto-fetches crypto data every 60 seconds

**Key Concepts:**
```yaml
services:
  kafka:        # Message broker
  producer:     # Your Python app (auto-runs)
  kafka-ui:     # Web interface
```

**Commands:**
```bash
docker-compose up -d      # Start everything
docker-compose down       # Stop everything
docker-compose ps         # Check status
docker logs <service>     # View logs
```

---

### **2. Dockerfile.producer** (Producer Container)
**Purpose:** Packages your Python producer as a Docker container

**What it does:**
1. Uses Python 3.11 slim image
2. Installs kafka-python
3. Copies producer.py
4. Runs producer automatically every 60 seconds

**Why Docker?**
- ✅ Runs automatically (no manual start)
- ✅ Restarts on failure
- ✅ Isolated environment
- ✅ Production-ready

---

### **3. producer.py** (Data Fetcher)
**Purpose:** Fetches crypto data from CoinGecko and sends to Kafka

**Flow:**
```python
1. Connect to Kafka
2. Fetch top 5 cryptos from CoinGecko
3. Add timestamp to each record
4. Send to Kafka topic "crypto.raw"
5. Wait 60 seconds
6. Repeat forever
```

**Key Functions:**
- `fetch_crypto_data()` - Gets data from CoinGecko API
- `create_producer()` - Creates Kafka connection
- `send_to_kafka()` - Sends messages
- `continuous_mode()` - Runs forever with retry logic

**Data Format (JSON):**
```json
{
  "id": "bitcoin",
  "name": "Bitcoin",
  "symbol": "btc",
  "current_price": 113136.0,
  "market_cap": 2254479801119,
  "price_change_percentage_24h": -2.26,
  "high_24h": 115854.0,
  "low_24h": 110256.0,
  "fetched_at": "2025-10-21T20:30:24Z"
}
```

---

### **4. consumer.py** (Data Reader)
**Purpose:** Reads messages from Kafka and displays them

**Usage:**
```bash
# Read 5 messages
python consumer.py --max 5

# Read from beginning
python consumer.py --from-beginning

# Read continuously (live stream)
python consumer.py --continuous
```

**What it does:**
1. Connects to Kafka
2. Subscribes to "crypto.raw" topic
3. Reads messages
4. Deserializes JSON
5. Displays nicely formatted output

---

### **5. check_messages.py** (Status Checker)
**Purpose:** Quickly see how many messages are in Kafka

**Usage:**
```bash
python check_messages.py
```

**Output:**
```
Total messages: 30
Bitcoin: 6 messages
Ethereum: 6 messages
...
First fetch: 2025-10-21T20:30:24
Last fetch: 2025-10-21T20:35:18
```

---

### **6. kafka_streaming.ipynb** (Interactive Tutorial)
**Purpose:** Learn Kafka step-by-step in Jupyter

**Covers:**
1. Fetching data
2. Producing to Kafka
3. Consuming from Kafka
4. Analyzing with Pandas

**Run it:**
```bash
jupyter notebook kafka_streaming.ipynb
```

---

## 🏗️ Architecture Explained

### Current Architecture (Phase 2):
```
┌─────────────┐
│  CoinGecko  │  External API (free tier)
│     API     │  • Bitcoin price
└─────┬───────┘  • Ethereum price
      │          • Market data
      │ HTTPS
      ▼
┌─────────────┐
│  Producer   │  Docker Container (auto-runs)
│  (Python)   │  • Fetches every 60 seconds
└─────┬───────┘  • Adds timestamp
      │          • Sends to Kafka
      │ Kafka Protocol
      ▼
┌─────────────┐
│    Kafka    │  Message Broker
│   Topic:    │  • Stores messages temporarily
│ crypto.raw  │  • Allows multiple readers
└─────┬───────┘  • Ordered by time
      │
      ├──────────────┬──────────────┐
      │              │              │
      ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│Kafka UI  │  │Consumer  │  │Your Apps │
│(Web)     │  │(Python)  │  │(Future)  │
└──────────┘  └──────────┘  └──────────┘
```

---

## 🔑 Key Concepts

### 1. **Kafka Topic**
Think of it as a "channel" or "feed" for messages.

**Topic:** `crypto.raw`
- Contains all crypto price messages
- Messages are ordered by time
- Multiple consumers can read simultaneously

### 2. **Producer**
Sends messages TO Kafka.

**Your producer:**
- Fetches from CoinGecko
- Formats as JSON
- Sends to topic

### 3. **Consumer**
Reads messages FROM Kafka.

**Consumer Groups:**
- Multiple consumers can read the same data
- Each gets their own "offset" (bookmark)
- Can replay from any point in time

### 4. **Message**
A single piece of data.

**Structure:**
- **Key:** `bitcoin` (coin ID)
- **Value:** Full JSON data
- **Timestamp:** When it was sent

### 5. **Offset**
Like a bookmark in a book.

**Example:**
- Message 0: First Bitcoin price
- Message 1: First Ethereum price
- Message 2: Second Bitcoin price
- ...

Consumer remembers: "I read up to offset 10"

---

## 🎯 Learning Path

### ✅ Phase 1: API Integration (Complete)
You learned:
- How to fetch data from REST APIs
- JSON parsing
- HTTP requests

### ✅ Phase 2: Kafka Streaming (Complete - Current)
You learned:
- Event streaming concepts
- Kafka producers & consumers
- Docker containerization
- Message queues
- Real-time data pipelines

**Skills Gained:**
- Docker & Docker Compose
- Kafka fundamentals
- Producer/Consumer pattern
- Automated data fetching
- Container orchestration

### ⏳ Phase 3: Spark Streaming (Next)
You will learn:
- Real-time data transformations
- Distributed processing
- Window functions (1-hour averages)
- Streaming aggregations

**What Spark does:**
```
Kafka → Spark → Transform/Aggregate → Output
```

**Example transformations:**
- Calculate price volatility
- 1-hour moving average
- Detect sudden price changes
- Group by coin

### ⏳ Phase 4: Iceberg Tables (Then)
You will learn:
- Data lake concepts
- **Permanent storage** ← Your data lives here forever
- Time-travel queries
- Schema evolution
- Partitioning strategies

**What Iceberg does:**
```
Spark → Iceberg → Parquet Files → S3/MinIO
```

**Benefits:**
- Query old data (time travel)
- Efficient storage (compressed)
- ACID transactions
- Schema changes without breaking

### ⏳ Phase 5: Trino Queries (Finally)
You will learn:
- SQL on data lakes
- Query optimization
- Distributed queries
- Analytics

**What Trino does:**
```sql
SELECT coin, AVG(price)
FROM iceberg.crypto_prices
WHERE date = '2025-10-21'
GROUP BY coin;
```

---

## 📊 Complete Pipeline (Future)

```
CoinGecko → Producer → Kafka → Spark → Iceberg → Trino → Dashboard
    ↓          ↓         ↓       ↓        ↓        ↓         ↓
Real-time   Auto     Stream  Transform  Store   Query    Visualize
  Data     Fetch              (1h avg)  Forever   SQL      Charts
```

---

## 🎓 What You're Building

### Real-World Use Cases:
1. **Crypto Trading Platform**
   - Real-time price monitoring
   - Historical analysis
   - Trend detection

2. **Data Analytics Platform**
   - Price correlations
   - Market cap changes
   - Volume analysis

3. **Alert System**
   - Price drop notifications
   - Volatility alerts
   - Portfolio tracking

---

## 🔧 Common Operations

### Check if everything is running:
```bash
docker-compose ps
```

### See live producer logs:
```bash
docker logs -f crypto-producer
```

### Count messages:
```bash
python check_messages.py
```

### Read latest messages:
```bash
python consumer.py --max 10
```

### View in browser:
```
http://localhost:8080
```

### Stop everything:
```bash
docker-compose down
```

### Start fresh (delete data):
```bash
docker-compose down -v
docker-compose up -d
```

---

## 🐛 Troubleshooting

### Producer not working?
```bash
docker logs crypto-producer
docker-compose restart producer
```

### Kafka not starting?
```bash
docker-compose down
docker-compose up -d
# Wait 30 seconds
```

### No messages?
```bash
# Check if producer is running
docker ps | grep producer

# Check if it's actually fetching
docker logs crypto-producer | tail -20
```

---

## 🎯 Current Capabilities

### What Works Now:
✅ Automatic data fetching (every 60 seconds)
✅ Streaming to Kafka
✅ Reading from Kafka
✅ Web UI monitoring
✅ Message counting
✅ Docker automation

### What Doesn't Work Yet:
❌ Data transformations (need Spark)
❌ Permanent storage (need Iceberg)
❌ SQL queries (need Trino)
❌ Data persistence across restarts

---

## 📚 Next Steps

**Ready for Phase 3 (Spark)?**
You'll add real-time transformations:
- Moving averages
- Volatility calculations
- Price change detection

**Want to skip to Phase 4 (Iceberg)?**
You'll add permanent storage:
- Data lives forever
- Time-travel queries
- Efficient storage

**Which interests you more?** 🚀
