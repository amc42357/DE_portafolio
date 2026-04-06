"""
Poll Open-Meteo (no API key) and publish JSON events to Redpanda/Kafka.
At-least-once delivery to the broker; consumers must tolerate duplicates.
"""

from __future__ import annotations

import json
import logging
import os
import time
from datetime import UTC, datetime
from typing import Any

import requests
from kafka import KafkaProducer
from kafka.errors import KafkaError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("producer")

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "redpanda:9092")
TOPIC = os.environ.get("KAFKA_TOPIC", "weather_samples")
INTERVAL_SEC = float(os.environ.get("POLL_INTERVAL_SEC", "8"))

CITIES: list[dict[str, Any]] = [
    {"city": "Mexico City", "lat": 19.4326, "lon": -99.1332},
    {"city": "Berlin", "lat": 52.52, "lon": 13.405},
    {"city": "Tokyo", "lat": 35.6762, "lon": 139.6503},
]


def fetch_meteo(lat: float, lon: float) -> dict[str, Any]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m",
        "timezone": "auto",
    }
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params=params,
        timeout=30,
        headers={"User-Agent": "portfolio-streaming/1.0"},
    )
    r.raise_for_status()
    return r.json()


def main() -> None:
    producer = KafkaProducer(
        bootstrap_servers=BOOTSTRAP.split(","),
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
        linger_ms=5,
        retries=5,
        acks="all",
    )
    logger.info("Producer ready topic=%s bootstrap=%s", TOPIC, BOOTSTRAP)

    while True:
        now = datetime.now(tz=UTC).isoformat()
        for c in CITIES:
            try:
                payload = fetch_meteo(c["lat"], c["lon"])
                event = {
                    "event_ts": now,
                    "city": c["city"],
                    "lat": c["lat"],
                    "lon": c["lon"],
                    "temperature_c": payload.get("current", {}).get("temperature_2m"),
                    "humidity_pct": payload.get("current", {}).get("relative_humidity_2m"),
                }
                future = producer.send(TOPIC, value=event)
                future.get(timeout=10)
                logger.info("Sent %s temp=%s", event["city"], event["temperature_c"])
            except (KafkaError, requests.RequestException) as e:
                logger.warning("Send/fetch failed: %s", e)
            time.sleep(0.3)
        producer.flush()
        time.sleep(INTERVAL_SEC)


if __name__ == "__main__":
    main()
