"""Lightweight checks without Airflow or Spark in the test environment."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dag_file_compiles() -> None:
    path = ROOT / "dags" / "lakehouse_batch_dag.py"
    src = path.read_text(encoding="utf-8")
    compile(src, str(path), "exec")


def test_silver_job_compiles() -> None:
    path = ROOT / "jobs" / "silver_transform.py"
    src = path.read_text(encoding="utf-8")
    compile(src, str(path), "exec")


def test_synthetic_script_compiles() -> None:
    path = ROOT / "scripts" / "generate_synthetic_bronze.py"
    src = path.read_text(encoding="utf-8")
    compile(src, str(path), "exec")
