from __future__ import annotations

import logging
import os
import time
from typing import Any

from portfolio.http_client import get_json
from portfolio.s3_utils import ensure_bucket, put_json

logger = logging.getLogger(__name__)

BUCKET = os.environ.get("LAKE_BUCKET", "lake")

CAPITALS: list[dict[str, Any]] = [
    {"city": "Mexico City", "lat": 19.4326, "lon": -99.1332},
    {"city": "Berlin", "lat": 52.52, "lon": 13.405},
    {"city": "Tokyo", "lat": 35.6762, "lon": 139.6503},
    {"city": "Austin", "lat": 30.2672, "lon": -97.7431},
]


def bronze_key(source: str, ds: str, name: str = "data.json") -> str:
    return f"bronze/source={source}/dt={ds}/{name}"


def ingest_open_meteo(ds: str) -> str:
    ensure_bucket(BUCKET)
    records: list[dict[str, Any]] = []
    for c in CAPITALS:
        params = {
            "latitude": c["lat"],
            "longitude": c["lon"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "timezone": "auto",
        }
        data = get_json("https://api.open-meteo.com/v1/forecast", params=params)
        records.append({"city": c["city"], "lat": c["lat"], "lon": c["lon"], "response": data})
        time.sleep(0.2)
    key = bronze_key("open_meteo", ds)
    put_json(BUCKET, key, records)
    logger.info("Wrote %s", key)
    return key


def ingest_rest_countries(ds: str) -> str:
    ensure_bucket(BUCKET)
    data = get_json("https://restcountries.com/v3.1/all")
    key = bronze_key("rest_countries", ds)
    put_json(BUCKET, key, data)
    logger.info("Wrote %s rows to %s", len(data), key)
    return key


def ingest_open_brewery(ds: str, max_pages: int = 30) -> str:
    ensure_bucket(BUCKET)
    all_rows: list[dict[str, Any]] = []
    base_urls = (
        "https://api.openbrewerydb.org/v1/breweries",
        "https://api.openbrewerydb.org/breweries",
    )
    last_error: Exception | None = None
    for page in range(1, max_pages + 1):
        batch = None
        for url in base_urls:
            try:
                batch = get_json(url, params={"page": page, "per_page": 50})
                break
            except Exception as e:  # noqa: BLE001 — try alternate public endpoint
                last_error = e
                batch = None
        if batch is None:
            if last_error:
                raise last_error
            break
        if not batch:
            break
        all_rows.extend(batch)
        time.sleep(0.15)
    key = bronze_key("open_brewery", ds)
    put_json(BUCKET, key, all_rows)
    logger.info("Wrote %s rows to %s", len(all_rows), key)
    return key
