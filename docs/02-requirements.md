# 02 - System Requirements

Every requirement has an ID, a way to verify it, and a status. Numeric targets are **initial targets**: they will be checked against the first experiments and adjusted if necessary. Any change must be explained in the thesis.

## 1. Functional requirements

| ID | Requirement | Verified by | Status |
|---|---|---|---|
| FR-1 | The generator creates synthetic events of four types (view, click, search, purchase) with a configurable rate, total volume and random seed | T-01, T-02 | Done |
| FR-2 | Events are ingested through a Kafka topic with several partitions | T-03, T-04, T-05 | Done |
| FR-3 | A Spark Structured Streaming job reads the topic, adds a `processed_at` timestamp and writes the events as Parquet files | T-06 | Planned |
| FR-4 | The processed data can be queried with SQL through DuckDB | T-06, T-07 | Planned |
| FR-5 | A simple popularity-based recommender produces top-N items from the item popularity mart | T-12 | Planned |
| FR-6 | Evaluation scripts run the experiments and write all metrics to CSV files | E1, E2, E3 | Planned |
| FR-7 | The whole environment starts from a clean checkout with documented commands | T-11 | Partly done (Kafka and generator) |
| FR-8 | A dimension data generator creates synthetic users (country, signup date) and items (category, price) with a seed | T-01 | Planned |
| FR-9 | A load script fills a DuckDB star schema from the Parquet files and the dimension data, assigns surrogate keys, removes duplicate events and records rejected rows with a reason | T-13, T-14 | Planned |
| FR-10 | Data marts (item popularity, user activity, latency summary) are built from the warehouse | T-15 | Planned |
| FR-11 | An optional Streamlit dashboard shows the marts, quality counters and experiment results, reading the warehouse read-only | T-16 | Planned |

## 2. Non-functional and measurable requirements

| ID | Quality | Requirement (initial target) | Verified by | Status |
|---|---|---|---|---|
| NFR-1 | Reliability | No event is lost between the generator and the Parquet output (0 lost) | T-04, T-06 | Kafka part verified |
| NFR-2 | Data quality | No duplicate `event_id` in the output (0 duplicates) | T-07 | Planned |
| NFR-3 | Data quality | 100% of output events contain all required fields with valid types | T-08 | Planned |
| NFR-4 | Throughput | The pipeline sustains at least 5,000 events/s without a growing backlog | E2 | Planned |
| NFR-5 | Latency | End-to-end latency p95 below 5 s at 5,000 events/s | E2 | Planned |
| NFR-6 | Scalability | Processing time grows approximately linearly with data volume (1x to 100x). The highest sustainable rate and the effect of parallelism are reported, including where scaling stops | E1, E2, E3 | Planned |
| NFR-7 | Resource usage | CPU and peak memory per container are measured in every run and stay within the memory limit given to Docker (value recorded in the thesis) | E1, E2, E3 | Planned |
| NFR-8 | Measurement validity | The generator reaches at least 98% of its target rate in every experiment | T-02, E-G | Verified at 5,000 events/s (99.9%) |
| NFR-9 | Reproducibility | The same seed produces the same event content. Every experiment configuration is repeated 3 to 5 times and reported with median and spread | T-01, evaluation protocol | Planned |
| NFR-10 | Clock validity | `processed_at` is never earlier than `created_at` (no negative latency) | T-09 | Planned |
| NFR-11 | Warehouse integrity | The warehouse has 0 fact rows without a matching dimension row and 0 duplicate `event_id`. Every valid staging row is either loaded or counted as rejected | T-13, T-14 | Planned |
| NFR-12 | Warehouse performance | Load time, warehouse size and query times are measured for three data volumes and reported with median and spread, and compared with querying the Parquet files directly | E4 | Planned |

## 3. Constraints

| ID | Constraint |
|---|---|
| C-1 | One laptop, no cluster and no cloud services |
| C-2 | Open-source tools only |
| C-3 | Everything runs in Docker, except the evaluation scripts and the generator during development |
| C-4 | The implementation and its evaluation must be finished within the Thesis I and Thesis II schedule |

## 4. Traceability

| Objective | Requirements |
|---|---|
| O1 | FR-1 to FR-4 |
| O2 | FR-7, C-1 to C-3 |
| O3 | NFR-1 to NFR-12 |
| O4 | NFR-4 to NFR-7, FR-6 |
| O5 | FR-5 |
| O6 | FR-8 to FR-10, NFR-11, NFR-12 |
