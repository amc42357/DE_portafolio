"""
Batch lakehouse DAG: bronze APIs -> silver PySpark -> GE -> dbt gold.
"""

from __future__ import annotations

import logging
import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

logger = logging.getLogger(__name__)

DEFAULT_ARGS = {
    "owner": "portfolio",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

BUCKET = os.environ.get("LAKE_BUCKET", "lake")
DATA_DIR = Path("/opt/airflow/data")
SILVER_MIRROR = DATA_DIR / "silver_mirror"


def _ensure_bucket() -> None:
    from portfolio.extractors import BUCKET
    from portfolio.s3_utils import ensure_bucket

    ensure_bucket(BUCKET)


def _ingest_meteo(**context) -> None:
    from portfolio.extractors import ingest_open_meteo

    ingest_open_meteo(context["ds"])


def _ingest_countries(**context) -> None:
    from portfolio.extractors import ingest_rest_countries

    ingest_rest_countries(context["ds"])


def _ingest_breweries(**context) -> None:
    from portfolio.extractors import ingest_open_brewery

    ingest_open_brewery(context["ds"])


def _run_spark_silver(**context) -> None:
    ds = context["ds"]
    from jobs.silver_transform import run_silver_for_date

    run_silver_for_date(ds)


def _sync_silver_local(**context) -> None:
    ds = context["ds"]
    from portfolio.s3_utils import download_prefix_to_local

    dest = SILVER_MIRROR / f"dt={ds}"
    if dest.exists():
        for p in dest.rglob("*"):
            if p.is_file():
                p.unlink()
    download_prefix_to_local(BUCKET, f"silver/dt={ds}/", str(dest))


def _run_ge(**context) -> None:
    ds = context["ds"]
    from portfolio.quality import validate_silver_mirror

    validate_silver_mirror(SILVER_MIRROR, ds)


def _dbt_run(**context) -> None:
    ds = context["ds"]
    cmd = [
        "dbt",
        "run",
        "--profiles-dir",
        "/opt/airflow/dbt_project",
        "--project-dir",
        "/opt/airflow/dbt_project",
        "--vars",
        f'{{"run_dt": "{ds}"}}',
    ]
    logger.info("Running: %s", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd="/opt/airflow/dbt_project")


def _dbt_test(**context) -> None:
    ds = context["ds"]
    cmd = [
        "dbt",
        "test",
        "--profiles-dir",
        "/opt/airflow/dbt_project",
        "--project-dir",
        "/opt/airflow/dbt_project",
        "--vars",
        f'{{"run_dt": "{ds}"}}',
    ]
    subprocess.run(cmd, check=True, cwd="/opt/airflow/dbt_project")


with DAG(
    dag_id="lakehouse_batch_v1",
    default_args=DEFAULT_ARGS,
    description="Bronze (APIs) -> Silver (PySpark) -> quality -> dbt marts",
    schedule=None,
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["portfolio", "batch", "pyspark", "dbt"],
) as dag:
    t_bucket = PythonOperator(task_id="ensure_lake_bucket", python_callable=_ensure_bucket)

    t_meteo = PythonOperator(task_id="bronze_open_meteo", python_callable=_ingest_meteo)
    t_countries = PythonOperator(task_id="bronze_rest_countries", python_callable=_ingest_countries)
    t_brew = PythonOperator(task_id="bronze_open_brewery", python_callable=_ingest_breweries)

    t_silver = PythonOperator(task_id="silver_pyspark", python_callable=_run_spark_silver)

    t_sync = PythonOperator(task_id="sync_silver_to_local", python_callable=_sync_silver_local)

    t_ge = PythonOperator(task_id="great_expectations_silver", python_callable=_run_ge)

    t_dbt = PythonOperator(task_id="dbt_run", python_callable=_dbt_run)
    t_dbt_test = PythonOperator(task_id="dbt_test", python_callable=_dbt_test)

    t_bucket >> [t_meteo, t_countries, t_brew] >> t_silver >> t_sync >> t_ge >> t_dbt >> t_dbt_test
