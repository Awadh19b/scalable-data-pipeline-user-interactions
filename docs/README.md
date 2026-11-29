# Project Documentation

**Project:** Design and Evaluation of a Scalable Data Engineering Pipeline for Large-Scale User Interaction Data
**Type:** Bachelor thesis (Thesis I, continuing in Thesis II), University of Nyíregyháza
**Author:** Awadh Abdullah Ahmed Baodhah
<<<<<<< HEAD
=======
**Repository:** <https://github.com/Awadh19b/scalable-data-pipeline-user-interactions>
**Last updated:** 2026-11-29
>>>>>>> 2096fed (Docs V2.0)


## Documents

<<<<<<< HEAD
| # | Document | Answers the question |
|---|---|---|
| 01 | [Problem and objectives](01-problem-and-objectives.md) | What problem is solved, what are the objectives and research questions, what is out of scope? |
| 02 | [Requirements](02-requirements.md) | What must the system do, and how is each requirement verified? |
| 03 | [Architecture](03-architecture.md) | What are the components, how do they connect, and why were these technologies chosen? |
| 04 | [Data model](04-data-model.md) | What does an event look like at each stage, and how is it stored? |
| 05 | [Evaluation plan](05-evaluation-plan.md) | Which metrics and experiments show throughput, latency, resource use and scalability? |
| 06 | [Development environment](06-development-environment.md) | Which tools and versions are used, and how is the project run? |
| 07 | [Testing plan and results](07-testing-plan.md) | Which tests exist, and which have been run with what result? |
| 08 | [Literature review plan](08-literature-review-plan.md) | Which topics and sources does the literature review cover? |
| 09 | [Decision log](09-decision-log.md) | Why was each major technical decision made? |
=======
| # | Document | Answers the question | Status |
|---|---|---|---|
| 01 | [Problem and objectives](01-problem-and-objectives.md) | What problem is solved, what are the objectives and research questions, what is out of scope? | Draft |
| 02 | [Requirements](02-requirements.md) | What must the system do, and how is each requirement verified? | Draft |
| 03 | [Architecture](03-architecture.md) | What are the components (including the data warehouse and the dashboard), how do they connect, and why were these technologies chosen? | Draft |
| 04 | [Data model](04-data-model.md) | What does an event look like at each stage, and what is the warehouse schema? | Draft |
| 05 | [Evaluation plan](05-evaluation-plan.md) | Which metrics and experiments show throughput, latency, resource use and scalability? | Draft |
| 06 | [Development environment](06-development-environment.md) | Which tools and versions are used, and how is the project run? | Draft |
| 07 | [Testing plan and results](07-testing-plan.md) | Which tests exist, and which have been run with what result? | Draft, results being added |
| 08 | [Literature review plan](08-literature-review-plan.md) | Which topics and sources does the literature review cover? | Plan only, sources not yet read |
| 09 | [Decision log](09-decision-log.md) | Why was each major technical decision made? | Draft |
>>>>>>> 2096fed (Docs V2.0)

## Implementation status

| Component | Status |
|---|---|
| Event generator (Python) | Done |
| Kafka broker in Docker Compose | Done |
| Spark Structured Streaming job | Planned |
| Parquet output | Planned |
| Dimension data generator (users, items) | Planned |
| DuckDB data warehouse (star schema and marts) | Planned |
| Popularity-based recommender | Planned |
| Streamlit dashboard (optional, for demonstration) | Planned |
| Evaluation scripts (metrics to CSV) | Planned |

"Done" means it runs and has been checked (see [testing results](07-testing-plan.md#4-results-log)). "Planned" means it is designed in these documents but not implemented yet.


## Conventions

| Prefix | Meaning | Example |
|---|---|---|
| `O` | Objective | O3 |
| `RQ` | Research question | RQ2 |
| `FR` / `NFR` | Functional / non-functional requirement | NFR-4 |
| `E` | Experiment | E2 |
| `T` | Test case | T-04 |
| `DD` | Design decision | DD-03 |


