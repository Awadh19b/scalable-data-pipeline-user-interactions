# 07 - Testing Plan and Results

## 1. Test levels

| Level | What is tested | How |
|---|---|---|
| Unit | Generator functions (event content, determinism) | Python tests, planned with pytest |
| Integration | Generator to Kafka, Kafka to Spark, Spark to Parquet | Scripts and command-line checks |
| System | Whole pipeline: no loss, no duplicates, valid schema, valid timestamps | Scripted end-to-end run plus DuckDB queries |
| Non-functional | Throughput, latency, resource use, scalability | Experiments E-G, E1, E2, E3 in [05 Evaluation plan](05-evaluation-plan.md) |

## 2. Test cases

| ID | Level | Test | Expected result | Requirement | Status |
|---|---|---|---|---|---|
| T-01 | Unit | Same seed twice gives the same sequence of `user_id`, `item_id`, `event_type` | Identical sequences | FR-1, NFR-9 | Planned |
| T-02 | Integration | Generator reaches its target rate at 1k, 5k and 10k events/s | Achieved rate at least 98% of target | FR-1, NFR-8 | Passed at 5k (see log) |
| T-03 | Integration | All created events are delivered to Kafka | Delivered = created, failed = 0 | FR-2 | Passed for 100k |
| T-04 | Integration | Kafka partition end offsets add up to the number of events sent | Sum of offsets = events sent | FR-2, NFR-1 | Passed for 100k |
| T-05 | Integration | Topic has the planned number of partitions | 4 partitions | FR-2 | Passed |
| T-06 | System | Number of rows in Parquet output equals events in Kafka | Equal | FR-3, FR-4, NFR-1 | Planned |
| T-07 | System | No duplicate `event_id` in the output | 0 duplicates | NFR-2 | Planned |
| T-08 | System | All required fields are present with valid types and values | 100% valid | NFR-3 | Planned |
| T-09 | System | `processed_at - created_at >= 0` for every event | No negative latency | NFR-10 | Planned |
| T-10 | System | Restart the Spark job during a run | No loss and no duplicates after recovery | NFR-1, NFR-2 | Planned, optional |
| T-11 | System | Fresh checkout, follow the documented commands | Pipeline starts and processes events | FR-7 | Planned |
| T-12 | System | Recommender top-N equals the DuckDB popularity query | Same items in the same order | FR-5 | Planned |
| T-13 | System | Fact rows plus rejected rows equal the valid rows in the Parquet files | Equal | FR-9, NFR-11 | Planned |
| T-14 | System | Check the fact table for rows without a dimension row and for duplicate `event_id` | 0 orphan rows, 0 duplicates | FR-9, NFR-11 | Planned |
| T-15 | System | Compare each mart with the same query on the fact table | Identical results | FR-10 | Planned |
| T-16 | System | Start the dashboard against the warehouse | Pages show data, the file is opened read-only | FR-11 | Planned (optional) |

## 3. Pass criteria

A test passes only if the expected result is observed and recorded in the log below with date, parameters and numbers. A failed test is recorded as well, together with the fix.

## 4. Results log

| Date | Test | Parameters | Result |
|---|---|---|---|
| 2026-11-28 | Generator dry run | `--dry-run --total 20 --rate 10` | 20 events created at 10 events/s, valid JSON, no Kafka needed |
| 2026-11-28 | T-05 | `kafka-topics.sh --describe` | PartitionCount 4, replication factor 1, a leader on each partition |
| 2026-11-28 | T-02, T-03 | Run ID `3df31638`, `--total 100000 --rate 5000` | 100,000 events created and delivered, 0 failed, elapsed 20.01 s, achieved rate 4,996 events/s (99.9% of target) |
| 2026-11-28 | T-04 | `kafka-get-offsets.sh` after the run | Partitions 25,047 + 25,000 + 25,162 + 24,791 = 100,000 events, equal to events sent, 0 lost |

These are functional checks from one run each. They are not repeated measurements and are not reported as experimental results.
