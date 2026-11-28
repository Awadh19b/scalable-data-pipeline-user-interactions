#!/usr/bin/env python3
"""Synthetic user-interaction event generator.

Sends JSON events (view / click / search / purchase) to a Kafka topic at a
controlled rate. The same --seed always produces the same event stream, so
workloads are reproducible.

Each event has a `created_at` timestamp (epoch milliseconds) taken at the
moment the event is created. It is used later to compute end-to-end latency:
    latency = processed_at (added by Spark) - created_at

At the end the script prints the rate it ACTUALLY achieved, so you can check
that the generator itself is not the bottleneck of your measurements.

Examples:
    python generator/generate_events.py --dry-run --total 20 --rate 10
    python generator/generate_events.py --total 100000 --rate 5000
"""
import argparse
import json
import random
import time
import uuid

EVENT_TYPES = ["view", "click", "search", "purchase"]
EVENT_WEIGHTS = [0.60, 0.25, 0.10, 0.05]
SEARCH_TERMS = ["laptop", "phone", "shoes", "book", "headphones", "camera", "watch", "bag"]


def make_event(rng, run_id, seq, n_users, n_items):
    event_type = rng.choices(EVENT_TYPES, weights=EVENT_WEIGHTS)[0]
    event = {
        "event_id": f"{run_id}-{seq:010d}",
        "user_id": rng.randint(1, n_users),
        "item_id": rng.randint(1, n_items),
        "event_type": event_type,
        "created_at": time.time_ns() // 1_000_000,
    }
    if event_type == "search":
        event["query"] = rng.choice(SEARCH_TERMS)
    elif event_type == "purchase":
        event["amount"] = round(rng.uniform(5, 500), 2)
    return event


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bootstrap", default="localhost:9092", help="Kafka bootstrap server")
    p.add_argument("--topic", default="user-events")
    p.add_argument("--total", type=int, default=10_000, help="total number of events to send")
    p.add_argument("--rate", type=int, default=1_000, help="target events per second")
    p.add_argument("--users", type=int, default=10_000, help="number of distinct users")
    p.add_argument("--items", type=int, default=5_000, help="number of distinct items")
    p.add_argument("--seed", type=int, default=42, help="random seed (same seed = same events)")
    p.add_argument("--run-id", default=None, help="prefix for event_id (default: random 8 chars)")
    p.add_argument("--dry-run", action="store_true", help="do not use Kafka, just print a few events")
    return p.parse_args()


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    run_id = args.run_id or uuid.uuid4().hex[:8]

    producer = None
    stats = {"delivered": 0, "failed": 0}

    def on_delivery(err, _msg):
        if err is None:
            stats["delivered"] += 1
        else:
            stats["failed"] += 1

    if not args.dry_run:
        from confluent_kafka import Producer  # imported here so --dry-run works without it

        producer = Producer({
            "bootstrap.servers": args.bootstrap,
            "linger.ms": 5,
            "queue.buffering.max.messages": 1_000_000,
        })

    tick = 0.05                       # send in small batches every 50 ms
    per_tick = args.rate * tick
    carry = 0.0
    sent = 0
    shown = 0
    start = time.perf_counter()
    next_tick = start

    print(f"run_id={run_id} topic={args.topic} total={args.total} target_rate={args.rate}/s dry_run={args.dry_run}")

    while sent < args.total:
        carry += per_tick
        n = min(int(carry), args.total - sent)
        carry -= int(carry)

        for _ in range(n):
            event = make_event(rng, run_id, sent, args.users, args.items)
            payload = json.dumps(event)
            if producer is None:
                if shown < 5:
                    print(payload)
                    shown += 1
            else:
                while True:
                    try:
                        producer.produce(args.topic, key=str(event["user_id"]), value=payload,
                                         on_delivery=on_delivery)
                        break
                    except BufferError:   # local queue full: wait for it to drain
                        producer.poll(0.1)
            sent += 1

        if producer is not None:
            producer.poll(0)

        next_tick += tick
        delay = next_tick - time.perf_counter()
        if delay > 0:
            time.sleep(delay)

    if producer is not None:
        producer.flush()

    elapsed = time.perf_counter() - start
    print("--- summary ---")
    print(f"events created : {sent}")
    if producer is not None:
        print(f"delivered      : {stats['delivered']}")
        print(f"failed         : {stats['failed']}")
    print(f"elapsed        : {elapsed:.2f} s")
    print(f"target rate    : {args.rate} events/s")
    print(f"achieved rate  : {sent / elapsed:.0f} events/s")


if __name__ == "__main__":
    main()
