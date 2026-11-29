# 04 - Data Model

## 1. Raw event (Kafka message)

Each message is one JSON object encoded as UTF-8. The message key is `user_id`, so all events of a user go to the same partition.

| Field | Type | Required | Description | Example |
|---|---|---|---|---|
| `event_id` | string | yes | Unique ID: run ID, a dash and a 10-digit sequence number | `3df31638-0000000021` |
| `user_id` | integer | yes | User who caused the event, 1 to number of users | `1170` |
| `item_id` | integer | yes | Item the event refers to, 1 to number of items | `4991` |
| `event_type` | string | yes | One of `view`, `click`, `search`, `purchase` | `click` |
| `created_at` | integer | yes | Creation time in epoch milliseconds, set by the generator | `1795831816711` |
| `query` | string | search only | Search term | `headphones` |
| `amount` | decimal | purchase only | Purchase amount | `149.90` |

Example message:

```json
{"event_id": "3df31638-0000000018", "user_id": 1655, "item_id": 3114,
 "event_type": "search", "created_at": 1795831816711, "query": "headphones"}
```

## 2. Synthetic data parameters

| Parameter | Default | Meaning |
|---|---|---|
| Event type mix | view 60%, click 25%, search 10%, purchase 5% | Probability of each event type |
| Users | 10,000 | Distinct `user_id` values, drawn uniformly |
| Items | 5,000 | Distinct `item_id` values, drawn uniformly |
| Seed | 42 | Same seed gives the same sequence of event contents |
| Rate | 1,000 events/s | Target arrival rate |

Uniform user and item selection is simpler than real traffic, where a few items are very popular. This is a known limitation (see [05 Evaluation plan](05-evaluation-plan.md#8-threats-to-validity)). A skewed distribution can be added as an extension.

## 3. Kafka topic design

| Property | Value |
|---|---|
| Topic name | `user-events` |
| Partitions | 4 (8 for the parallelism experiment E3) |
| Replication factor | 1 (single broker) |
| Key | `user_id` |
| Value | JSON event |

## 4. Processed event (Parquet staging), planned

The processed event contains all raw fields plus fields added by Spark.

| Field | Type | Added by | Purpose |
|---|---|---|---|
| all raw fields | as above | generator | Content of the event |
| `processed_at` | bigint, epoch ms | Spark | End of end-to-end latency measurement |
| `kafka_partition` | int | Spark (Kafka source) | Traceability and loss analysis |
| `kafka_offset` | bigint | Spark (Kafka source) | Traceability and loss analysis |

The output layout of the Parquet files (single folder or partitioned by date or event type) will be decided when the Spark job is built and recorded in the [decision log](09-decision-log.md).

```mermaid
erDiagram
  RAW_EVENT {
    string event_id PK
    int user_id
    int item_id
    string event_type
    bigint created_at
    string query "search only"
    float amount "purchase only"
  }
  PROCESSED_EVENT {
    string event_id PK
    int user_id
    int item_id
    string event_type
    bigint created_at
    string query
    float amount
    bigint processed_at
    int kafka_partition
    bigint kafka_offset
  }
  RAW_EVENT ||--|| PROCESSED_EVENT : "transformed by Spark"
```

## 5. Dimension data (users and items), planned

The events contain only identifiers. To give the warehouse dimensions real attributes, a second generator script creates synthetic dimension data with a seed, so it is reproducible.

| File | Fields | Values |
|---|---|---|
| Users | `user_id`, `country`, `signup_date` | One row per user. Country from a fixed list of country codes, signup date drawn from a fixed period |
| Items | `item_id`, `category`, `price` | One row per item. Category from a fixed list, price drawn uniformly from a range |

The dimension data is static during a run. Changes over time (slowly changing dimensions) are an optional extension.

## 6. Data warehouse (star schema), planned

The warehouse is a DuckDB database. The **grain** of the fact table is one row per valid event. Dimension tables use surrogate keys (`*_key`) that are assigned during the load.

```mermaid
erDiagram
  FACT_EVENT {
    string event_id PK
    int user_key FK
    int item_key FK
    int event_type_key FK
    int date_key FK
    bigint created_at
    bigint processed_at
    decimal amount
  }
  DIM_USER {
    int user_key PK
    int user_id
    string country
    date signup_date
  }
  DIM_ITEM {
    int item_key PK
    int item_id
    string category
    decimal price
  }
  DIM_EVENT_TYPE {
    int event_type_key PK
    string event_type
  }
  DIM_DATE {
    int date_key PK
    date full_date
    int year
    int month
    int day
    int weekday
  }
  DIM_USER ||--o{ FACT_EVENT : "user_key"
  DIM_ITEM ||--o{ FACT_EVENT : "item_key"
  DIM_EVENT_TYPE ||--o{ FACT_EVENT : "event_type_key"
  DIM_DATE ||--o{ FACT_EVENT : "date_key"
```

| Table | Type | Grain and key | Main attributes |
|---|---|---|---|
| `fact_event` | Fact | One row per event, key `event_id` | Keys of the four dimensions, `created_at`, `processed_at`, `amount` |
| `dim_user` | Dimension | One row per user, key `user_key` | `user_id`, `country`, `signup_date` |
| `dim_item` | Dimension | One row per item, key `item_key` | `item_id`, `category`, `price` |
| `dim_event_type` | Dimension | One row per event type | `event_type` |
| `dim_date` | Dimension | One row per calendar day | `full_date`, `year`, `month`, `day`, `weekday` |
| `mart_item_popularity` | Mart | One row per item | `views`, `clicks`, `purchases`, `score` |
| `mart_user_activity` | Mart | One row per user | Number of events and purchases, last event time |
| `mart_latency_summary` | Mart | One row per run | Latency percentiles (p50, p95, p99), number of events |
| `rejected_event` | Quality | One row per rejected event | `event_id`, reason |

Foreign keys are not enforced as constraints during the bulk load, because enforcement slows loading. Integrity is checked by tests instead (T-14): no fact row may have a missing dimension row.

### Planned DDL

The statements below are planned and have not been executed yet. They will be validated when the load script is written.

```sql
CREATE TABLE dim_user (
    user_key    INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL,
    country     VARCHAR,
    signup_date DATE
);
CREATE TABLE dim_item (
    item_key INTEGER PRIMARY KEY,
    item_id  INTEGER NOT NULL,
    category VARCHAR,
    price    DECIMAL(10, 2)
);
CREATE TABLE dim_event_type (
    event_type_key INTEGER PRIMARY KEY,
    event_type     VARCHAR NOT NULL
);
CREATE TABLE dim_date (
    date_key  INTEGER PRIMARY KEY,   -- for example 20261128
    full_date DATE NOT NULL,
    year      INTEGER,
    month     INTEGER,
    day       INTEGER,
    weekday   INTEGER
);
CREATE TABLE fact_event (
    event_id       VARCHAR PRIMARY KEY,
    user_key       INTEGER NOT NULL,
    item_key       INTEGER NOT NULL,
    event_type_key INTEGER NOT NULL,
    date_key       INTEGER NOT NULL,
    created_at     BIGINT  NOT NULL,
    processed_at   BIGINT  NOT NULL,
    amount         DECIMAL(10, 2)
);
```

## 7. Analytical queries, planned

Checks on the staging files:

```sql
-- Row count and duplicates
SELECT COUNT(*) AS events, COUNT(DISTINCT event_id) AS distinct_events
FROM read_parquet('data/processed/*.parquet');

-- End-to-end latency percentiles (ms)
SELECT quantile_cont(processed_at - created_at, [0.5, 0.95, 0.99]) AS latency_ms
FROM read_parquet('data/processed/*.parquet');
```

Item popularity mart (the weights are an initial choice and are not tuned):

```sql
CREATE TABLE mart_item_popularity AS
SELECT i.item_id,
       i.category,
       COUNT(*) FILTER (WHERE t.event_type = 'view')     AS views,
       COUNT(*) FILTER (WHERE t.event_type = 'click')    AS clicks,
       COUNT(*) FILTER (WHERE t.event_type = 'purchase') AS purchases,
       COUNT(*) FILTER (WHERE t.event_type = 'view')
       + 3 * COUNT(*) FILTER (WHERE t.event_type = 'click')
       + 10 * COUNT(*) FILTER (WHERE t.event_type = 'purchase') AS score
FROM fact_event f
JOIN dim_item i       USING (item_key)
JOIN dim_event_type t USING (event_type_key)
GROUP BY i.item_id, i.category;
```

Orphan check (expected result: 0):

```sql
SELECT COUNT(*) AS orphan_rows
FROM fact_event f
LEFT JOIN dim_user u ON u.user_key = f.user_key
LEFT JOIN dim_item i ON i.item_key = f.item_key
WHERE u.user_key IS NULL OR i.item_key IS NULL;
```
