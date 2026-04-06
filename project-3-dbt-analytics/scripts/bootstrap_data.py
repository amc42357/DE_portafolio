#!/usr/bin/env python3
"""Generate Parquet batches under data/raw for dbt staging (no external APIs)."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def write_initial() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    n = 120
    df = pd.DataFrame(
        {
            "event_id": np.arange(1, n + 1, dtype=np.int64),
            "event_ts": pd.date_range("2024-06-01", periods=n, freq="h"),
            "metric_value": rng.normal(10, 2, size=n),
            "country_code": rng.choice(["MX", "DE", "JP", "US"], size=n),
        }
    )
    path = RAW / "batch_001.parquet"
    df.to_parquet(path, index=False)
    print(f"Wrote {len(df)} rows to {path}")


def write_append() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(99)
    n = 40
    start_id = 10_000
    df = pd.DataFrame(
        {
            "event_id": np.arange(start_id, start_id + n, dtype=np.int64),
            "event_ts": pd.date_range("2024-06-10", periods=n, freq="30min"),
            "metric_value": rng.normal(12, 1.5, size=n),
            "country_code": rng.choice(["MX", "CA", "FR"], size=n),
        }
    )
    path = RAW / "batch_002.parquet"
    df.to_parquet(path, index=False)
    print(f"Wrote {len(df)} rows to {path} (run dbt again for incremental load)")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["initial", "append"], default="initial")
    args = p.parse_args()
    if args.mode == "initial":
        write_initial()
    else:
        write_append()


if __name__ == "__main__":
    main()
