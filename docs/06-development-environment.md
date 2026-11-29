# 06 - Development Environment

## 1. Hardware and operating system

Fill in these values before running the experiments. They must be reported in the thesis.

| Item | Value |
|---|---|
| Machine | TODO: laptop model |
| CPU | TODO: model, physical cores, logical cores |
| RAM | TODO: total GB |
| Disk | TODO: type (SSD) and free space |
| Operating system | Windows, TODO: version |
| Memory and CPU limit given to Docker Desktop | TODO |
| Power mode during experiments | Plugged in, high performance |

## 2. Software

| Tool | Version | Purpose |
|---|---|---|
| Docker Desktop with Docker Compose | TODO: record `docker --version` | Runs Kafka and Spark |
| Kafka | `apache/kafka:3.9.0` (image) | Ingestion |
| Python | 3.14 (virtual environment in `.venv`) | Generator and scripts |
| confluent-kafka | 2.16.2 | Kafka producer library |
| Spark / PySpark | TBD when the Spark job is added | Processing |
| DuckDB | TBD | Data warehouse and analytics |
| Streamlit | TBD, optional | Demonstration dashboard |
| dbt (dbt-duckdb) | Not decided | Possible management of warehouse transformations (DD-15) |
| Git and GitHub | TODO: record `git --version` | Version control, public repository |
| VS Code | any recent version | Editor |

Python 3.14 is very new and PySpark may not support it. Spark therefore runs inside Docker, so the host Python version does not matter for the processing job (see [DD-09](09-decision-log.md)).

## 3. Repository structure

```
.
├── docker-compose.yml          Kafka (Spark will be added)
├── generator/
│   └── generate_events.py      synthetic event generator
├── requirements.txt            Python dependencies
├── docs/                       this documentation
└── README.md                   quick start
```

Planned additions: `spark/` (streaming job), `warehouse/` (schema, load script, marts), `generator/generate_dimensions.py` (dimension data), `analysis/` (queries, recommender), `dashboard/` (optional Streamlit app), `experiments/` (evaluation scripts), `results/` (CSV files).

## 4. Running the project

The commands are in the [README](../README.md#quick-start). In short:

1. Start Docker Desktop and wait until the engine is running.
2. `docker compose up -d`
3. Create the topic `user-events` with 4 partitions.
4. Create the virtual environment and run `pip install -r requirements.txt`.
5. Run `python generator/generate_events.py --total 100000 --rate 5000`.
6. Check the event count with `kafka-get-offsets.sh`.

## 5. Common problems

| Problem | Cause | Fix |
|---|---|---|
| `failed to connect to the docker API ... dockerDesktopLinuxEngine` | Docker Desktop is not running | Start Docker Desktop and wait for "Engine running", then check with `docker info` |
| Topic command fails with connection error | Kafka is still starting | Wait 15 seconds and run it again |
| PowerShell refuses to run `Activate.ps1` | Script execution policy | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again |
| Topic has 1 partition instead of 4 | Topic was auto-created by the generator | Delete the topic and create it again with `--partitions 4` |

## 6. Version log

| Date | Change |
|---|---|
| 2026-11-28 | Kafka broker in Docker Compose, event generator, README. First test: 100,000 events sent and counted in Kafka |
| 2026-11-29 | Optional Kafka UI profile added. Documentation extended with the data warehouse, dimension data and the optional dashboard |
