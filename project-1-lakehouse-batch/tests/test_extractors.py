from __future__ import annotations

import json
from unittest.mock import patch

import pytest
from moto import mock_aws

from portfolio.extractors import BUCKET, bronze_key, ingest_open_meteo


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setenv("LAKE_BUCKET", "lake")
    monkeypatch.delenv("MINIO_ENDPOINT", raising=False)
    monkeypatch.setenv("MINIO_ACCESS_KEY", "test")
    monkeypatch.setenv("MINIO_SECRET_KEY", "test")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


@mock_aws
@patch("portfolio.extractors.get_json")
def test_ingest_open_meteo_writes_s3(mock_get, env):
    import boto3

    from portfolio.s3_utils import ensure_bucket

    ensure_bucket(BUCKET)
    mock_get.return_value = {
        "current": {
            "temperature_2m": 21.0,
            "relative_humidity_2m": 50.0,
            "wind_speed_10m": 10.0,
        }
    }
    key = ingest_open_meteo("2024-01-01")
    assert key == bronze_key("open_meteo", "2024-01-01")
    obj = boto3.client("s3").get_object(Bucket=BUCKET, Key=key)
    data = json.loads(obj["Body"].read().decode())
    assert len(data) >= 1
    assert "city" in data[0]
