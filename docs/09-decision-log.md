# 09 - Decision Log

Each decision records what was decided, why, and what was rejected. If a decision changes, the old entry is kept and marked as superseded, so the history stays visible.

| ID | Decision | Reason | Alternatives rejected | Basis | Status |
|---|---|---|---|---|---|
| DD-01 | The thesis focuses on the data engineering pipeline. The recommender is a small secondary demo | The supervisor stated that the main contribution must be the design and experimental evaluation of the pipeline | A machine-learning focused thesis | Supervisor feedback | Accepted |
| DD-02 | Kafka is used for ingestion | Partitioned, replayable log, standard in event streaming, partitions allow parallelism experiments | RabbitMQ, Redpanda, Pulsar | Supervisor suggestion, technical fit | Accepted |
| DD-03 | Spark Structured Streaming is the single processing engine | The supervisor asked for scalability to be demonstrated experimentally, which needs a processing engine with configurable parallelism. PySpark fits the author's Python and SQL skills | Apache Flink (steeper learning curve in Python), using both engines (supervisor advised choosing one), plain Python consumer | Supervisor feedback | Accepted |
| DD-04 | Processed data is stored as Parquet and queried with DuckDB | Columnar format that DuckDB reads directly, no database server to run | PostgreSQL, MinIO, a lakehouse format such as Delta or Iceberg | Technical fit for single-machine scale | Accepted |
| DD-05 | Redis and a FastAPI serving layer are not part of the system | They would add components that are not evaluated. The recommender reads the processed data through DuckDB. An earlier design with a Redis feature store and ALS serving was replaced | Redis feature store, FastAPI service, ALS model | Scope reduction after supervisor feedback | Accepted |
| DD-06 | The data is synthetic, produced by a custom generator | Rate, volume and seed must be controllable and reproducible. Public datasets such as MovieLens are small and have no controllable arrival rate | MovieLens or other public datasets as the main source | Evaluation needs | Accepted |
| DD-07 | Kafka runs as a single node. The topic has 4 partitions, and 8 for the parallelism experiment E3 | One laptop. Partitions must be at least the highest parallelism tested | Multi-broker cluster | Constraint C-1 | Accepted |
| DD-08 | Latency is `processed_at - created_at`, and the generator runs in a container during latency experiments so both timestamps use the same clock | Docker Desktop on Windows runs containers in a virtual machine whose clock can differ from the host clock | Generator on the host with no check | Evaluation validity | Pending implementation |
| DD-09 | Spark runs in Docker | The host has Python 3.14, which PySpark may not support yet, and Spark needs Java. A container avoids both problems and keeps the setup reproducible | Installing Java and PySpark on Windows | Setup constraint | Accepted |
| DD-10 | Volume and arrival rate are separate experiments. E1 (volume) uses a preloaded backlog, E2 (rate) uses a live arrival rate | The supervisor asked to distinguish the two. A preloaded backlog measures capacity without the arrival rate | One combined experiment | Supervisor feedback | Accepted |
| DD-11 | The code and documents are kept in a public GitHub repository with a README and run instructions | Required for the Thesis I assessment | Email only | Supervisor requirement | Accepted |
| DD-12 | Parquet output layout (single folder or partitioned) | To be decided when the Spark job is built | | | Open |
