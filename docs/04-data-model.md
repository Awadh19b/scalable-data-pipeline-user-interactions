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

## 4. Processed event (Parquet), planned

The processed event contains all raw fields plus fields added by Spark.

| Field | Type | Added by | Purpose |
|---|---|---|---|
| all raw fields | as above | generator | Content of the event |
| `processed_at` | bigint, epoch ms | Spark | End of end-to-end latency measurement |
| `kafka_partition` | int | Spark (Kafka source) | Traceability and loss analysis |
| `kafka_offset` | bigint | Spark (Kafka source) | Traceability and loss analysis |

The output layout (single folder or partitioned by date or event type) will be decided when the Spark job is built and recorded in the [decision log](09-decision-log.md).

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
  ITEM_POPULARITY {
    int item_id PK
    int views
    int clicks
    int purchases
    float score
  }
  RAW_EVENT ||--|| PROCESSED_EVENT : "transformed by Spark"
  PROCESSED_EVENT }o--|| ITEM_POPULARITY : "aggregated by DuckDB"
```

## 5. Analytical views (DuckDB), planned

These queries are planned and will be validated when the Parquet output exists.

Count events and check for duplicates:

```sql
SELECT COUNT(*)                  AS events,
       COUNT(DISTINCT event_id)  AS distinct_events
FROM read_parquet('data/processed/*.parquet');
```

End-to-end latency percentiles in milliseconds:

```sql
SELECT quantile_cont(processed_at - created_at, [0.5, 0.95, 0.99]) AS latency_ms
FROM read_parquet('data/processed/*.parquet');
```

Item popularity for the recommender (the weights are an initial choice):

```sql
SELECT item_id,
       COUNT(*) FILTER (WHERE event_type = 'view')     AS views,
       COUNT(*) FILTER (WHERE event_type = 'click')    AS clicks,
       COUNT(*) FILTER (WHERE event_type = 'purchase') AS purchases,
       COUNT(*) FILTER (WHERE event_type = 'view')
       + 3 * COUNT(*) FILTER (WHERE event_type = 'click')
       + 10 * COUNT(*) FILTER (WHERE event_type = 'purchase') AS score
FROM read_parquet('data/processed/*.parquet')
GROUP BY item_id
ORDER BY score DESC
LIMIT 10;
```
