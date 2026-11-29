# 05 - Evaluation Plan

The goal of the evaluation is to answer RQ1 to RQ4 with measurements, not with claims. The plan separates three different ways of increasing the load, as requested by the supervisor:

- **Data volume**: how much data the pipeline has to process in total
- **Arrival rate**: how fast events arrive per second
- **Parallelism**: how many tasks process the data at the same time

## 1. Metrics

| Metric | Definition | Unit | How it is measured |
|---|---|---|---|
| Processing throughput | Events written / (time of last event written - time of first event read) | events/s | Output row count and job timestamps |
| Sustained throughput | Highest arrival rate at which the backlog stays bounded | events/s | Backlog = Kafka end offsets minus offsets processed by Spark, sampled every second |
| Processing time | Wall-clock time from job start until the last event is written | s | Job log |
| End-to-end latency | `processed_at - created_at` per event, reported as p50, p95, p99 | ms | DuckDB query on the output |
| CPU usage | CPU % per container, mean and maximum | % | `docker stats`, sampled every second |
| Memory usage | Memory per container, peak | MB | `docker stats`, sampled every second |
| Data loss | Events sent - events in output | count | Generator summary vs output row count |
| Duplicates | Rows - distinct `event_id` | count | DuckDB query |
| Generator accuracy | Achieved rate / target rate | % | Generator summary |
| Warehouse load time | Time to load the staging files into the fact and dimension tables and to build the marts | s | Timer around the load script |
| Warehouse size | Size of the DuckDB file | MB | File size |
| Query time | Time of a fixed set of analytical queries on the star schema and directly on the Parquet files, cold and warm | ms | Timer around each query, median of repeats |
| Rejected rows | Rows rejected during the load (invalid or duplicate) | count | Load script log |

Latency includes waiting for the next micro-batch. The trigger interval is fixed per experiment and reported with the results.

## 2. Experiments

| ID | Name | Goal | Varied | Fixed | Reported |
|---|---|---|---|---|---|
| E-G | Generator capacity | Find the highest rate the generator reaches within 2% of target, so the generator never limits an experiment | Target rate | Volume | Achieved rate, generator CPU |
| E1 | Volume scaling | How processing cost grows with data volume (RQ1, RQ3) | Total volume: 100k, 1M, 10M events | Parallelism, topic content preloaded | Processing time, throughput, CPU, peak memory |
| E2 | Arrival-rate scaling | How latency and backlog behave as events arrive faster, and where the pipeline stops keeping up (RQ1, RQ2, RQ3) | Arrival rate: for example 1k, 2k, 5k, 10k, 20k events/s, up to the generator ceiling from E-G | Volume 1M, parallelism | Latency p50/p95/p99, backlog over time, sustained throughput |
| E3 | Parallelism scaling | Whether more parallel tasks give more throughput, and where it stops (RQ3, RQ4) | Spark local[N] with N = 1, 2, 4, 8 (up to the number of logical cores) | Volume 10M, preloaded | Processing time, speed-up S(N) = T(1)/T(N), efficiency S(N)/N, CPU, memory |
| E4 | Warehouse load and query performance | How load time, size and query time of the data warehouse grow with data volume, and how star-schema queries compare with queries on the raw Parquet files (RQ5) | Volume: 100k, 1M, 10M events (the Parquet output of E1) | Schema, queries, hardware | Load time, rows per second, warehouse size, median query time (cold and warm) on the star schema and on Parquet, rejected rows |

Design notes:

- **E1 uses a preloaded backlog.** All events are written to Kafka first, then the Spark job processes them as fast as it can. This measures processing capacity versus volume without mixing in the arrival rate. Latency is not reported for E1, because events wait in the backlog.
- **E2 uses a live arrival rate.** The generator sends at a fixed rate while Spark runs. This measures latency and the point where the backlog starts to grow.
- **E3 needs at least as many Kafka partitions as the highest N.** The topic is created with 8 partitions for this experiment.
- **E4 runs after E1.** It reuses the Parquet files that E1 produces, loads them into the warehouse and runs the same fixed set of queries on the star schema and on the Parquet files. Each query is run several times, and cold and warm runs are reported separately, because DuckDB caches data after the first run.
- **The dashboard is not running during any experiment**, because it would use CPU and memory.
- The numbers above are initial values. They will be reduced or extended depending on what the laptop can handle, and the final values recorded in the thesis.

## 3. Run protocol

For every run:

1. Record the environment: CPU, RAM, OS, Docker, Kafka and Spark versions, power mode (laptop plugged in, high-performance mode).
2. Reset: stop the stack, remove volumes and the output folder, start the stack, create the topic.
3. Do one warm-up run per configuration and discard it.
4. Execute the experiment 5 times (at least 3). Start `docker stats` sampling before the run and stop it after.
5. Run the quality checks (loss, duplicates, schema, no negative latency). A run with unexpected loss or duplicates is reported, not silently discarded.
6. Append one row per run to the results CSV and keep the raw logs.

Result CSV columns: `experiment, run_id, repetition, volume, target_rate, achieved_rate, parallelism, trigger_interval_s, events_sent, events_out, duplicates, processing_time_s, throughput_eps, latency_p50_ms, latency_p95_ms, latency_p99_ms, cpu_mean_pct, cpu_max_pct, mem_peak_mb`.

## 4. Analysis

- Report the median and the spread (minimum and maximum, or interquartile range) of the repetitions, not a single value.
- Plots: processing time vs volume (E1), latency percentiles and backlog vs rate (E2), speed-up and efficiency vs parallelism (E3), load time and query time vs volume (E4).
- Identify the scalability limit explicitly: the rate at which the backlog starts to grow (E2) and the parallelism beyond which speed-up flattens (E3). A flat or negative result is a valid finding.

## 5. Acceptance criteria

The measured results are compared with the targets in [02 Requirements](02-requirements.md) (NFR-4 to NFR-8). A missed target is reported with an explanation, not hidden.

## 6. Preliminary measurement (done)

First generator and ingestion test on 2026-11-28: 100,000 events at a target of 5,000 events/s reached 4,996 events/s (99.9%), with 100,000 events delivered and 0 failed. Details are in [07 Testing plan](07-testing-plan.md#4-results-log). This is a functional check, not an experiment, and it is not repeated enough to be reported as a result.

## 7. Clock consistency

`created_at` is set by the generator and `processed_at` by Spark. If the two come from different clocks, the latency is wrong. Docker Desktop on Windows runs containers in a Linux virtual machine whose clock can differ from the Windows clock. For the latency experiments the generator is therefore run in a container too, so both timestamps come from the same clock. Test T-09 (no negative latency) checks this in every run.

## 8. Threats to validity

| Threat | Effect | Mitigation |
|---|---|---|
| Generator and Spark share the same CPU | Generator work can slow the pipeline | Limit generator CPU, log achieved rate, run E-G first |
| Clock differences between host and containers | Wrong latency values | Run generator in a container, check T-09 |
| Laptop thermal throttling and background programs | Noisy results | Plugged in, high-performance mode, close other programs, repeat runs |
| Docker Desktop overhead | Lower absolute numbers than native Linux | State it, compare configurations on the same setup |
| Synthetic uniform data | Real data is skewed | State it, optional skewed generator as extension |
| Single machine | Results do not predict cluster behaviour | State it, limit conclusions to single-machine scaling |
| First-run effects (JVM warm-up, caches) | Slower first run | Discard a warm-up run |
| DuckDB caching | Warm queries are faster than cold queries | Report cold and warm query times separately |
| Dashboard or other tools running | Extra load on CPU and memory | Stop the dashboard and the Kafka UI during experiments |
