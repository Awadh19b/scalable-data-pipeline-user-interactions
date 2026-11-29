# 01 - Problem Statement and Objectives

## 1. Context

Online services such as shops, streaming platforms and news sites record user interactions continuously: views, clicks, searches and purchases. Applications such as recommendation systems depend on this data, but the data first has to be collected, processed and stored reliably and quickly. Building such a pipeline requires choices about ingestion, processing, storage and parallelism, and each choice affects how fast the pipeline is, how much hardware it needs and how it behaves when the load grows.

## 2. Problem statement

How can a pipeline for large volumes of user interaction events be designed and implemented with open-source data engineering tools, and how do its throughput, latency, resource usage and scalability change when the data volume, the event arrival rate and the level of parallelism increase?

The problem is studied experimentally on a single machine with a reproducible, containerised setup. "Scalable" is not assumed: it is demonstrated by measurement, including the point where the pipeline stops scaling.

## 3. Aim

Design, implement and experimentally evaluate a data engineering pipeline that ingests, processes and stores user interaction events in a data warehouse and makes them available to a simple recommendation component.

## 4. Objectives

| ID | Objective | Addressed in |
|---|---|---|
| O1 | Design a pipeline architecture for ingesting, processing and storing user interaction events | [03 Architecture](03-architecture.md), [04 Data model](04-data-model.md) |
| O2 | Implement a working prototype with Kafka, Spark Structured Streaming, Parquet and DuckDB in a reproducible Docker environment | [06 Development environment](06-development-environment.md) |
| O3 | Define measurable criteria and a measurement method: throughput, latency, processing time, CPU and memory use, data quality | [02 Requirements](02-requirements.md), [05 Evaluation plan](05-evaluation-plan.md) |
| O4 | Evaluate the pipeline experimentally for increasing data volume, increasing arrival rate and increasing parallelism, with repeated runs, and identify its scalability limits | [05 Evaluation plan](05-evaluation-plan.md) |
| O5 | Show how the processed data can be consumed by a simple popularity-based recommender (secondary objective) | [02 Requirements](02-requirements.md) FR-5 |
| O6 | Model the processed events in a dimensional data warehouse (star schema with data marts) in DuckDB and evaluate its load and query performance | [03 Architecture](03-architecture.md), [04 Data model](04-data-model.md), [05 Evaluation plan](05-evaluation-plan.md) |

## 5. Research questions

| ID | Question | Answered by |
|---|---|---|
| RQ1 | How does the throughput of the pipeline change as the data volume and the event rate increase? | E1, E2 |
| RQ2 | What end-to-end latency does the pipeline achieve under different workload levels? | E2 |
| RQ3 | How do CPU and memory usage change as the workload and the level of parallelism increase? | E1, E2, E3 |
| RQ4 | Does the pipeline scale when parallelism is increased, and where do the limits appear? | E3 |
| RQ5 | How do the load time and the query time of the data warehouse change with data volume, and how do they compare with querying the Parquet files directly? | E4 |

O6 and RQ5 were added after the first agreement with the supervisor. They are proposed and still have to be confirmed with the supervisor (see [DD-13](09-decision-log.md)).

## 6. Scope

**In scope**

- A synthetic event generator with controllable rate, volume and random seed
- Ingestion with a single-node Kafka broker
- Stream processing with Spark Structured Streaming in local mode
- Storage as Parquet files (staging) and a dimensional data warehouse in DuckDB (star schema and marts)
- Synthetic dimension data for users and items
- Data quality checks (loss, duplicates, schema validity)
- Experiments on volume, arrival rate and parallelism, with repeated runs
- A simple popularity-based recommendation demo
- An optional Streamlit dashboard for demonstration (not part of the evaluation)

**Out of scope**

- Quality of the recommendation algorithm (no machine-learning evaluation)
- Multi-node clusters and cloud deployment
- Real production data
- Security, authentication and user privacy features
- Long-running operation, monitoring dashboards and alerting
- Dashboard design: the dashboard is only a demonstration tool

## 7. Expected contribution

- A documented, reproducible reference pipeline that anyone can start with Docker Compose
- A measurement method for end-to-end latency and throughput that separates data volume from arrival rate
- A dimensional data warehouse design with measured load and query performance
- Experimental results with repeated measurements, including an analysis of where scaling stops

## 8. Assumptions and limitations

- All components run on one laptop, so the results describe single-machine behaviour and are not a prediction for a real cluster.
- The data is synthetic. Its distribution (for example uniformly random users and items) is simpler than real traffic.
- The generator and the processing job share the same CPU, which can influence measurements. This is controlled and documented in [05 Evaluation plan](05-evaluation-plan.md#8-threats-to-validity).
