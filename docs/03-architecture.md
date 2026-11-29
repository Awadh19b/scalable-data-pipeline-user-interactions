# 03 - Architecture

## 1. Overview

The system is a pipeline with a data warehouse at its end. A generator creates user interaction events, Kafka receives and stores them in order, and a Spark Structured Streaming job processes them and writes Parquet files (the staging area). A load step then models the data in a DuckDB data warehouse with a star schema, together with synthetic dimension data about users and items. Data marts built from the warehouse feed a simple popularity-based recommender and an optional Streamlit dashboard.

Green blocks are implemented. Yellow dashed blocks are planned.

```mermaid
flowchart LR
  A["Event generator<br/>Python"] -->|"JSON events"| B["Kafka topic<br/>user-events<br/>4 partitions"]
  B -->|"micro-batches"| C["Spark Structured<br/>Streaming<br/>adds processed_at"]
  C -->|"Parquet"| D[("Parquet files<br/>staging")]
  D -->|"load and model"| E[("DuckDB data warehouse<br/>star schema and marts")]
  H["Dimension data<br/>users and items"] -->|"load"| E
  E --> F["Popularity-based<br/>recommender"]
  E -.-> G["Streamlit dashboard<br/>optional"]
  classDef done fill:#d4edda,stroke:#2e7d32,color:#000;
  classDef planned fill:#fff3cd,stroke:#f9a825,stroke-dasharray:5 3,color:#000;
  class A,B done;
  class C,D,E,F,G,H planned;
```

## 2. Components

| Component | Technology | Responsibility | Input | Output | Status |
|---|---|---|---|---|---|
| Event generator | Python, confluent-kafka | Creates synthetic events at a controlled rate and volume, stamps `created_at` | Parameters (rate, total, seed) | JSON messages in Kafka | Done |
| Ingestion | Kafka 3.9 (KRaft, single node) | Receives events, stores them in ordered partitions, decouples producer from consumer | JSON messages | Partitioned log `user-events` | Done |
| Processing | Spark Structured Streaming (PySpark), local mode | Reads the topic in micro-batches, validates events, adds `processed_at`, writes the output | Kafka topic | Parquet files | Planned |
| Staging | Parquet files | Columnar, compressed storage of the processed events | Spark output | Files in `data/processed/` | Planned |
| Dimension data generator | Python | Creates synthetic users (country, signup date) and items (category, price) with a seed | Parameters, seed | Dimension files | Planned |
| Data warehouse | DuckDB | Loads staging data and dimension data into a star schema, assigns surrogate keys, removes duplicates, counts rejected rows, builds data marts | Parquet and dimension files | `data/warehouse.duckdb` | Planned |
| Recommender | Python and SQL | Computes top-N popular items from the item popularity mart | Mart | Ranked item list | Planned |
| Dashboard | Streamlit (optional) | Shows marts, quality counters and experiment results for demonstration | Marts, result files | Web page | Planned |
| Evaluation scripts | Python | Run experiments, sample resource usage, write metrics to CSV | Configuration | CSV result files | Planned |
| Environment | Docker Compose | Starts Kafka (and Spark) in reproducible containers | `docker-compose.yml` | Running services | Partly done |

## 3. Deployment view

Everything runs on one laptop. Kafka and Spark run as containers in one Docker Compose network. The generator, the warehouse load scripts and the dashboard run as Python processes. Containers reach Kafka at `kafka:19092`, tools on the laptop at `localhost:9092`.

```mermaid
flowchart LR
  subgraph Laptop["Laptop - Windows with Docker Desktop"]
    GEN["Event generator<br/>Python script"]
    subgraph Docker["Docker Compose network"]
      K["kafka<br/>apache/kafka 3.9.0"]
      S["spark - planned<br/>Structured Streaming"]
    end
    FS[("Parquet files<br/>data/processed")]
    WH[("DuckDB warehouse<br/>data/warehouse.duckdb")]
    REC["Recommender"]
    DASH["Streamlit dashboard<br/>optional"]
  end
  GEN -->|"localhost:9092"| K
  K -->|"kafka:19092"| S
  S --> FS
  FS -->|"load"| WH
  WH --> REC
  WH -.->|"read only"| DASH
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

## 5. Data warehouse design

The warehouse is a DuckDB database file with three layers:

| Layer | Content | Created by |
|---|---|---|
| Staging | Parquet files with processed events, plus the dimension files | Spark job and dimension generator |
| Warehouse | Star schema: `fact_event` and the dimensions `dim_user`, `dim_item`, `dim_event_type`, `dim_date` | Load script (SQL) |
| Marts | `mart_item_popularity`, `mart_user_activity`, `mart_latency_summary` | SQL on the warehouse |

The schema is described in [04 Data model](04-data-model.md#6-data-warehouse-star-schema).

**Load procedure (initial version: full load).**

1. Load the dimension files into `dim_user` and `dim_item` and assign surrogate keys.
2. Fill `dim_event_type` and `dim_date` from the events.
3. Read the Parquet files, remove duplicate `event_id` values, and look up the surrogate keys.
4. Write valid rows to `fact_event`. Rows that cannot be loaded (missing key, invalid value) go to a rejected-rows table with a reason, so that every event is either loaded or counted as rejected.
5. Build the marts with SQL.

Incremental loading (upsert of new files only) and slowly changing dimensions are optional extensions.

**Constraints.** DuckDB allows one writing process per database file. The dashboard therefore opens the file read-only or reads exported files, and it is not running during experiments.

**Why a warehouse.** The star schema and the load step are central data engineering work: modelling, key management, deduplication and quality control. They also create new measurable quantities (load time, size, query time) that are evaluated in experiment E4 ([05 Evaluation plan](05-evaluation-plan.md)).

## 6. Technology selection and justification

| Technology | Why it belongs | Alternatives considered | Why not the alternative |
|---|---|---|---|
| Kafka | Partitioned, replayable log, standard for event ingestion. Partitions give a direct handle for parallelism experiments. Suggested direction from the supervisor | RabbitMQ, Redpanda, Pulsar | RabbitMQ is a queue, not a replayable log. Redpanda and Pulsar are valid but add no value for this thesis and are less common |
| Spark Structured Streaming | One engine for stream processing with a SQL-like DataFrame API in Python. Parallelism is configurable, which is needed to show scalability experimentally. Supervisor suggested Spark or Flink and asked for one of them | Apache Flink, Kafka Streams, plain Python consumer | Flink has a steeper learning curve in Python. Kafka Streams needs Java. A plain consumer would not demonstrate a distributed processing engine |
| Parquet | Columnar, compressed, standard format for analytics. DuckDB reads it directly | CSV, JSON, Delta Lake, Iceberg | CSV and JSON are slow and large. Table formats add complexity that this scale does not need |
| DuckDB (as data warehouse) | Embedded analytical SQL engine, no server, reads Parquet directly, fast on a single machine, supports the star schema and marts | PostgreSQL, ClickHouse | A database server would add a component to run and explain without improving the evaluation |
| Streamlit (optional) | Turns a Python script into a web dashboard without a server setup or front-end code. Used for demonstration only | Grafana, Jupyter notebook, Apache Superset | Grafana and Superset need extra services. A notebook is not interactive for a live demo. Not part of the evaluation |
| Docker Compose | Reproducible environment, one command to start | Manual installation | Not reproducible for the reader or the examiner |
<<<<<<< HEAD
| Python | Generator, evaluation scripts, recommender | Java, Scala | PySpark and DuckDB both have Python APIs |
=======
| Python | Generators, load scripts, evaluation scripts, recommender, dashboard | Java, Scala | Python is the author's main language, and PySpark and DuckDB both have Python APIs |
>>>>>>> 2096fed (Docs V2.0)

**Under consideration, not decided:** dbt (with the dbt-duckdb adapter) could manage the warehouse transformations as versioned SQL models with built-in tests. It would add one tool, so the decision is open (DD-15).

## 7. Delivery and ordering notes

- Events are keyed by `user_id`, so all events of one user go to the same partition and keep their order. Ordering between partitions is not guaranteed.
- The generator currently uses default producer settings. Duplicates are therefore checked by tests (T-07, T-14), not assumed to be absent.
- Spark will use a checkpoint directory so that the job can resume after a restart without reprocessing or losing events (tested in T-10).

## 8. Design constraints

- A single-node Kafka broker with replication factor 1 means no fault tolerance. Fault tolerance is not part of the evaluation.
- Kafka partitions limit the read parallelism of Spark. The topic needs at least as many partitions as the highest parallelism tested in E3 (see [05 Evaluation plan](05-evaluation-plan.md)).

## 9. Not included

Redis, a serving API (FastAPI), PostgreSQL, MinIO, Airflow and Grafana are not part of the architecture. See [09 Decision log](09-decision-log.md) for the reasons.
