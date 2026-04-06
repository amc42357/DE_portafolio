"""Minimal CDC topic consumer for the portfolio (Kafka API via Redpanda)."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time

from kafka import KafkaConsumer
from kafka.errors import KafkaError

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("cdc_consumer")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Print Debezium JSON messages from Kafka topics.")
    p.add_argument(
        "--bootstrap",
        default=os.environ.get("KAFKA_BOOTSTRAP", "localhost:39092"),
        help="Kafka bootstrap servers (host port matches docker-compose port mapping).",
    )
    p.add_argument(
        "--topics",
        default=os.environ.get(
            "TOPICS",
            "cdc_demo.public.customers,cdc_demo.public.orders",
        ),
        help="Comma-separated topic names.",
    )
    p.add_argument(
        "--max-messages",
        type=int,
        default=int(os.environ.get("MAX_MESSAGES", "30")),
        help="Stop after this many messages (0 = unlimited until Ctrl+C).",
    )
    p.add_argument(
        "--wait-seconds",
        type=float,
        default=float(os.environ.get("WAIT_SECONDS", "20")),
        help="Seconds to wait for first message (snapshot can be slow).",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    topics = [t.strip() for t in args.topics.split(",") if t.strip()]
    if not topics:
        logger.error("No topics provided")
        sys.exit(1)

    consumer = KafkaConsumer(
        *topics,
        bootstrap_servers=[args.bootstrap],
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        value_deserializer=lambda b: json.loads(b.decode("utf-8")) if b else None,
    )

    count = 0
    deadline = time.monotonic() + args.wait_seconds
    try:
        while True:
            if args.max_messages and count >= args.max_messages:
                break
            try:
                records = consumer.poll(timeout_ms=2000)
            except KafkaError as e:
                logger.warning("poll: %s", e)
                continue
            if not records:
                if time.monotonic() > deadline and count == 0:
                    logger.warning(
                        "No messages yet after %.0fs — is the connector RUNNING? "
                        "Try: curl -s http://localhost:8083/connectors/cdc-demo-connector/status",
                        args.wait_seconds,
                    )
                    deadline = time.monotonic() + 60.0
                continue
            for _tp, batch in records.items():
                for record in batch:
                    payload = record.value
                    print(json.dumps(payload, ensure_ascii=False, indent=2))
                    count += 1
                    if args.max_messages and count >= args.max_messages:
                        return
    except KeyboardInterrupt:
        logger.info("Stopped by user")
    finally:
        consumer.close()


if __name__ == "__main__":
    main()
