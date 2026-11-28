# 03 - Architecture

## 1. Overview

The system is a linear pipeline. A generator creates user interaction events, Kafka receives and stores them in order, a Spark Structured Streaming job processes them, the results are stored as Parquet files, and DuckDB queries those files for analysis and for a simple recommender.

Green blocks are implemented. Yellow dashed blocks are planned.

```mermaid
flowchart LR
  A["Event generator<br/>Python"] -->|"JSON events"| B["Kafka topic<br/>user-events<br/>4 partitions"]
  B -->|"micro-batches"| C["Spark Structured<br/>Streaming<br/>adds processed_at"]
  C -->|"Parquet"| D[("Parquet files")]
  D -->|"SQL"| E["DuckDB"]
  E --> F["Popularity-based<br/>recommender"]
  classDef done fill:#d4edda,stroke:#2e7d32,color:#000;
  classDef planned fill:#fff3cd,stroke:#f9a825,stroke-dasharray:5 3,color:#000;
  class A,B done;
  class C,D,E,F planned;
```

## 2. Components

| Component | Technology | Responsibility | Input | Output | Status |
|---|---|---|---|---|---|
| Event generator | Python, confluent-kafka | Creates synthetic events at a controlled rate and volume, stamps `created_at` | Parameters (rate, total, seed) | JSON messages in Kafka | Done |
| Ingestion | Kafka 3.9 (KRaft, single node) | Receives, stores and orders events in partitions, decouples producer from consumer | JSON messages | Partitioned log `user-events` | Done |
| Processing | Spark Structured Streaming (PySpark), local mode | Reads the topic in micro-batches, validates, adds `processed_at`, writes output | Kafka topic | Parquet files | Planned |
| Storage | Parquet files | Columnar, compressed storage of processed events | Spark output | Files in `data/processed/` | Planned |
| Analytics | DuckDB | SQL queries over the Parquet files: quality checks, latency statistics, popularity | Parquet files | Query results, CSV | Planned |
| Recommender | Python and SQL | Computes top-N popular items from processed data | DuckDB query | Ranked item list | Planned |
| Evaluation scripts | Python | Run experiments, sample resource usage, write metrics to CSV | Configuration | CSV result files | Planned |
| Environment | Docker Compose | Starts Kafka (and Spark) in reproducible containers | `docker-compose.yml` | Running services | Partly done |

## 3. Deployment view

Everything runs on one laptop. Kafka and Spark run as containers in one Docker Compose network. The generator and DuckDB run as Python processes. Containers reach Kafka at `kafka:19092`, tools on the laptop at `localhost:9092`.

```mermaid
flowchart LR
  subgraph Laptop["Laptop - Windows with Docker Desktop"]
    GEN["Event generator<br/>Python script"]
    subgraph Docker["Docker Compose network"]
      K["kafka<br/>apache/kafka 3.9.0"]
      S["spark - planned<br/>Structured Streaming"]
    end
    FS[("Parquet files<br/>data/processed")]
    DB["DuckDB<br/>Python and SQL"]
    REC["Recommender"]
  end
  GEN -->|"localhost:9092"| K
  K -->|"kafka:19092"| S
  S --> FS
  FS --> DB
  DB --> REC
```

During the final experiments the generator may also run in a container, so that all timestamps come from the same clock (see [DD-08](09-decision-log.md)).

## 4. Event lifecycle and latency measurement

Each event carries a creation time and receives a processing time. End-to-end latency is the difference between the two.

```mermaid
sequenceDiagram
  autonumber
  participant G as Generator
  participant K as Kafka user-events
  participant S as Spark job
  participant P as Parquet files
  participant D as DuckDB
  G->>G: create event and set created_at (t0)
  G->>K: produce with key = user_id
  K-->>G: delivery report
  S->>K: read next micro-batch
  K-->>S: events
  S->>S: validate and add processed_at (t1)
  S->>P: append Parquet files
  D->>P: SQL query for counts and latency
  Note over G,S: latency = processed_at - created_at
```

The latency therefore includes the time in the generator buffer, in Kafka, waiting for the next micro-batch, and in Spark. The micro-batch trigger interval is a fixed experiment parameter and is reported with the results.

## 5. Technology selection and justification

| Technology | Why it belongs | Alternatives considered | Why not the alternative |
|---|---|---|---|
| Kafka | Partitioned, replayable log, standard for event ingestion. Partitions give a direct handle for parallelism experiments. Suggested direction from the supervisor | RabbitMQ, Redpanda, Pulsar | RabbitMQ is a queue, not a replayable log. Redpanda and Pulsar are valid but add no value for this thesis and are less common |
| Spark Structured Streaming | One engine for stream processing with a SQL-like DataFrame API in Python. Parallelism is configurable, which is needed to show scalability experimentally. Supervisor suggested Spark or Flink and asked for one of them | Apache Flink, Kafka Streams, plain Python consumer | Flink has a steeper learning curve in Python. Kafka Streams needs Java. A plain consumer would not demonstrate a distributed processing engine |
| Parquet | Columnar, compressed, standard format for analytics. DuckDB reads it directly | CSV, JSON, Delta Lake, Iceberg | CSV and JSON are slow and large. Table formats add complexity that this scale does not need |
| DuckDB | Embedded analytical SQL engine, no server, reads Parquet files directly, fast on a single machine | PostgreSQL, ClickHouse | A database server would add a component to run and explain without improving the evaluation |
| Docker Compose | Reproducible environment, one command to start | Manual installation | Not reproducible for the reader or the examiner |
| Python | Generator, evaluation scripts, recommender | Java, Scala | Python is the author's main language, and PySpark and DuckDB both have Python APIs |

## 6. Delivery and ordering notes

- Events are keyed by `user_id`, so all events of one user go to the same partition and keep their order. Ordering between partitions is not guaranteed.
- The generator currently uses default producer settings. Duplicates are therefore checked by tests (T-07), not assumed to be absent.
- Spark will use a checkpoint directory so that the job can resume after a restart without reprocessing or losing events (tested in T-10).

## 7. Design constraints

- A single-node Kafka broker with replication factor 1 means no fault tolerance. Fault tolerance is not part of the evaluation.
- Kafka partitions limit the read parallelism of Spark. The topic needs at least as many partitions as the highest parallelism tested in E3 (see [05 Evaluation plan](05-evaluation-plan.md)).

## 8. Not included

Redis, a serving API (FastAPI), PostgreSQL and MinIO are not part of the architecture. See [09 Decision log](09-decision-log.md) for the reasons.
