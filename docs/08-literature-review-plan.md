# 08 - Literature Review Plan



## 1. Purpose

The literature review must show what is already known about building and evaluating stream-processing pipelines, which similar solutions exist, and where this thesis fits. It also supports the technology choices in [03 Architecture](03-architecture.md).

## 2. Questions the review answers

| # | Question | Used in |
|---|---|---|
| L1 | Which architectural patterns exist for batch and stream data processing (Lambda, Kappa)? | 03 Architecture |
| L2 | How do Kafka and Spark Structured Streaming work, and what guarantees do they give? | 03 Architecture, technology justification |
| L3 | How are throughput and latency of stream-processing systems measured in existing work? | 05 Evaluation plan |
| L4 | Which similar pipelines and benchmarks exist, and what did they find about scaling? | Related work, comparison with results |
| L5 | Why are columnar formats and embedded analytical databases suitable at this scale? | Technology justification |
| L6 | How do recommender systems use interaction data, and what do they need from a pipeline? | Context, O5 |
| L7 | How is a dimensional model (star schema) designed, and when is it better than querying flat files? | 04 Data model, O6 |

## 3. Candidate sources

<<<<<<< HEAD
| Topic | Candidate source |
|---|---|
| Kafka design | Kreps, Narkhede, Rao: "Kafka: a distributed messaging system for log processing" (NetDB 2011) |
| Structured Streaming | Armbrust et al.: "Structured Streaming: A Declarative API for Real-Time Applications in Apache Spark" (SIGMOD 2018) |
| Spark overview | Zaharia et al.: "Apache Spark: A Unified Engine for Big Data Processing" (Communications of the ACM, 2016) |
| Streaming benchmarks | Karimov et al.: "Benchmarking Distributed Stream Data Processing Systems" (ICDE 2018) |
| Streaming benchmarks | Chintapalli et al.: Yahoo streaming benchmark paper (2016) |
| Lambda and Kappa | Kreps: "Questioning the Lambda Architecture" (O'Reilly Radar, 2014) |
| Lambda architecture | Marz and Warren: "Big Data: Principles and Best Practices of Scalable Realtime Data Systems" (Manning, 2015) |
| Data systems fundamentals | Kleppmann: "Designing Data-Intensive Applications" (O'Reilly, 2017) |
| DuckDB | Raasveldt and Mühleisen: "DuckDB: an Embeddable Analytical Database" (SIGMOD 2019) |
| Official documentation | Apache Kafka, Apache Spark Structured Streaming, Apache Parquet, DuckDB documentation |
| Recommender context | One survey or textbook chapter on recommender systems |
=======
| Topic | Candidate source | Status |
|---|---|---|
| Kafka design | Kreps, Narkhede, Rao: "Kafka: a distributed messaging system for log processing" (NetDB 2011) | To read |
| Structured Streaming | Armbrust et al.: "Structured Streaming: A Declarative API for Real-Time Applications in Apache Spark" (SIGMOD 2018) | To read |
| Spark overview | Zaharia et al.: "Apache Spark: A Unified Engine for Big Data Processing" (Communications of the ACM, 2016) | To read |
| Streaming benchmarks | Karimov et al.: "Benchmarking Distributed Stream Data Processing Systems" (ICDE 2018) | To read |
| Streaming benchmarks | Chintapalli et al.: Yahoo streaming benchmark paper (2016) | To find and read |
| Lambda and Kappa | Kreps: "Questioning the Lambda Architecture" (O'Reilly Radar, 2014) | To read |
| Lambda architecture | Marz and Warren: "Big Data: Principles and Best Practices of Scalable Realtime Data Systems" (Manning, 2015) | To read relevant chapters |
| Data systems fundamentals | Kleppmann: "Designing Data-Intensive Applications" (O'Reilly, 2017) | To read relevant chapters |
| DuckDB | Raasveldt and Mühleisen: "DuckDB: an Embeddable Analytical Database" (SIGMOD 2019) | To read |
| Dimensional modelling | Kimball and Ross: "The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling" (Wiley, 3rd edition, 2013) | To read relevant chapters |
| Official documentation | Apache Kafka, Apache Spark Structured Streaming, Apache Parquet, DuckDB, Streamlit documentation (and dbt, only if it is adopted) | Use for technical details |
| Recommender context | One survey or textbook chapter on recommender systems | To choose |
>>>>>>> 2096fed (Docs V2.0)

