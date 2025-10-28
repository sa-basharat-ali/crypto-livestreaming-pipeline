-- OHLC Candlestick Query for Crypto Data
-- Aggregates raw price data into Open-High-Low-Close candles at specified intervals

-- 1-Minute Candlesticks
CREATE OR REPLACE VIEW iceberg.crypto.ohlc_1min AS
SELECT
    coin_id,
    name,
    symbol,
    date_trunc('minute', ingested_at) as candle_start,
    arbitrary(market_cap_rank) as market_cap_rank,

    -- OHLC prices
    min_by(current_price, ingested_at) as open,
    max(current_price) as high,
    min(current_price) as low,
    max_by(current_price, ingested_at) as close,

    -- Volume and market cap
    avg(market_cap) as avg_market_cap,
    avg(total_volume) as avg_volume,

    -- Metadata
    count(*) as tick_count,
    min(ingested_at) as window_start,
    max(ingested_at) as window_end
FROM iceberg.crypto.raw_prices
GROUP BY
    coin_id,
    name,
    symbol,
    date_trunc('minute', ingested_at)
ORDER BY candle_start DESC;

-- 5-Minute Candlesticks
CREATE OR REPLACE VIEW iceberg.crypto.ohlc_5min AS
SELECT
    coin_id,
    name,
    symbol,
    date_trunc('minute', ingested_at - interval '0' minute +
               interval '5' minute * floor(extract(minute from ingested_at) / 5)) as candle_start,
    arbitrary(market_cap_rank) as market_cap_rank,

    -- OHLC prices
    min_by(current_price, ingested_at) as open,
    max(current_price) as high,
    min(current_price) as low,
    max_by(current_price, ingested_at) as close,

    -- Volume and market cap
    avg(market_cap) as avg_market_cap,
    avg(total_volume) as avg_volume,

    -- Metadata
    count(*) as tick_count,
    min(ingested_at) as window_start,
    max(ingested_at) as window_end
FROM iceberg.crypto.raw_prices
GROUP BY
    coin_id,
    name,
    symbol,
    date_trunc('minute', ingested_at - interval '0' minute +
               interval '5' minute * floor(extract(minute from ingested_at) / 5))
ORDER BY candle_start DESC;

-- Example Queries:

-- Get latest 1-minute candles for all coins
-- SELECT * FROM iceberg.crypto.ohlc_1min ORDER BY candle_start DESC LIMIT 20;

-- Get Bitcoin 5-minute candles
-- SELECT * FROM iceberg.crypto.ohlc_5min WHERE coin_id = 'bitcoin' ORDER BY candle_start DESC LIMIT 10;

-- Get price change percentage per candle
-- SELECT
--   coin_id,
--   candle_start,
--   open,
--   close,
--   ((close - open) / open * 100) as change_pct
-- FROM iceberg.crypto.ohlc_1min
-- WHERE coin_id = 'bitcoin'
-- ORDER BY candle_start DESC
-- LIMIT 10;
