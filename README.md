# Scalable Data Engineering Pipeline for Large-Scale User Interaction Data

Bachelor thesis project: design and experimental evaluation of a data pipeline
that ingests, processes and stores user interaction events (views, clicks,
searches, purchases). The main focus is the pipeline and its measured
performance (throughput, latency, resource usage, scalability).

## Architecture

```
Event Generator -> Kafka -> Spark Structured Streaming -> Parquet (staging)
                                                          |
   Dimension data (users, items) ------------------------> DuckDB data warehouse (star schema, marts)
                                                          |
                                          simple recommender, optional Streamlit dashboard
```

| Stage | Tool | Status |
|---|---|---|
| Event generator | Python | done |
| Ingestion | Kafka (Docker) | done |
| Processing | Spark Structured Streaming | planned |
| Staging storage | Parquet | planned |
| Dimension data | Python generator (users, items) | planned |
| Data warehouse | DuckDB (star schema and marts) | planned |
| Recommendation demo | popularity-based | planned |
| Dashboard | Streamlit (optional, demo only) | planned |

## Requirements

- Docker Desktop (with Docker Compose)
- Python 3.10+

## Quick start

### 1. Start Kafka

```bash
docker compose up -d
```

### 2. Create the topic (4 partitions, so parallelism can be tested later)

```bash
docker exec kafka /opt/kafka/bin/kafka-topics.sh --create --topic user-events --partitions 4 --replication-factor 1 --bootstrap-server localhost:9092
```

### 3. Install the generator's dependencies

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 4. Run the generator

Test without Kafka first:

```bash
python generator/generate_events.py --dry-run --total 20 --rate 10
```

Then send real events:

```bash
python generator/generate_events.py --total 100000 --rate 5000
```

The script prints the rate it actually achieved. If this is lower than the
target rate, the generator itself is the bottleneck and the measurements
are not valid.

### 5. Check that events arrived

```bash
docker exec kafka /opt/kafka/bin/kafka-console-consumer.sh --topic user-events --from-beginning --max-messages 5 --bootstrap-server localhost:9092
```

Count the events in the topic (sum of the end offsets of all partitions):

```bash
docker exec kafka /opt/kafka/bin/kafka-get-offsets.sh --topic user-events --bootstrap-server localhost:9092
```

### 6. Stop

```bash
docker compose down        # keep the data
docker compose down -v     # also delete the Kafka data
```

## Event format

```json
{"event_id": "a1b2c3d4-0000000001", "user_id": 1034, "item_id": 2090,
 "event_type": "view", "created_at": 1795831027472}
```

- `event_type`: view, click, search or purchase
- search events also have `query`, purchase events also have `amount`
- `created_at`: epoch milliseconds, set when the event is created. Used to
  compute end-to-end latency (`processed_at - created_at`).
- Same `--seed` = same stream of events (reproducible workloads).

## Documentation

Full project documentation, with diagrams, is in the [`docs/`](docs/README.md) folder:

| Document | Content |
|---|---|
| [01 Problem and objectives](docs/01-problem-and-objectives.md) | Problem, objectives, research questions, scope |
| [02 Requirements](docs/02-requirements.md) | Functional and measurable requirements |
| [03 Architecture](docs/03-architecture.md) | Components, diagrams, warehouse design, technology justification |
| [04 Data model](docs/04-data-model.md) | Event schema, Kafka topic, Parquet output, warehouse star schema |
| [05 Evaluation plan](docs/05-evaluation-plan.md) | Metrics, experiments, run protocol |
| [06 Development environment](docs/06-development-environment.md) | Tools, versions, how to run |
| [07 Testing plan and results](docs/07-testing-plan.md) | Test cases and results so far |
| [08 Literature review plan](docs/08-literature-review-plan.md) | Topics and sources |
| [09 Decision log](docs/09-decision-log.md) | Why each technical decision was made |

## Project structure

```
.
├── docker-compose.yml            Kafka broker (Spark will be added)
├── generator/
│   └── generate_events.py        synthetic event generator
├── requirements.txt              Python dependencies
├── docs/                         project documentation
└── README.md
```

Planned folders: `spark/`, `warehouse/`, `dashboard/` (optional), `experiments/` and `results/`.

## Roadmap

- [x] Kafka in Docker
- [x] Event generator with controlled rate
- [ ] Spark Structured Streaming job (Kafka -> Parquet, adds `processed_at`)
- [ ] Dimension data generator (users, items)
- [ ] DuckDB data warehouse: star schema, load script, marts
- [ ] Data quality checks (no loss, no duplicates, no orphan keys)
- [ ] Evaluation: volume, rate, parallelism and warehouse experiments
- [ ] Simple recommendation demo
- [ ] Optional Streamlit dashboard
