"""
Generate partitioned Parquet for manual Spark / scale experiments (not used by the default DAG).

Requires: pip install pyarrow numpy (or use project dev extras if added).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.dataset as ds


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Write synthetic partitioned Parquet (local disk) for tuning demos.",
    )
    p.add_argument("--rows", type=int, default=1_000_000, help="Total row count.")
    p.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/synthetic_bronze"),
        help="Root directory for the dataset.",
    )
    p.add_argument(
        "--partitions",
        type=int,
        default=8,
        help="Number of Hive-style partition combinations (dt x region).",
    )
    p.add_argument(
        "--seed",
        type=int,
        default=42,
        help="RNG seed for reproducibility.",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    rng = np.random.default_rng(args.seed)
    n = args.rows
    # Two partition keys: synthetic dt bucket and region code
    dt_labels = np.array([f"2024-01-{i % 28 + 1:02d}" for i in range(args.partitions)])
    regions = np.array([f"R{i % 8}" for i in range(args.partitions)])

    dt_idx = rng.integers(0, len(dt_labels), size=n)
    reg_idx = rng.integers(0, len(regions), size=n)
    dts = dt_labels[dt_idx]
    regs = regions[reg_idx]

    table = pa.table(
        {
            "id": pa.array(rng.integers(0, 1_000_000_000, size=n, dtype=np.int64)),
            "metric_a": rng.random(n),
            "metric_b": rng.integers(0, 10_000, size=n, dtype=np.int32),
            "dt": dts,
            "region": regs,
        }
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    ds.write_dataset(
        table,
        args.output_dir,
        format="parquet",
        partitioning=["dt", "region"],
        existing_data_behavior="overwrite_or_ignore",
    )
    print(f"Wrote ~{n} rows under {args.output_dir.resolve()} (partitioned by dt, region).")


if __name__ == "__main__":
    main()
