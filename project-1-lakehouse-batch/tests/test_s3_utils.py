from __future__ import annotations

import json

import boto3
import pytest
from moto import mock_aws

from portfolio.s3_utils import ensure_bucket, put_json


@pytest.fixture
def aws_credentials(monkeypatch):
    monkeypatch.delenv("MINIO_ENDPOINT", raising=False)
    monkeypatch.setenv("MINIO_ACCESS_KEY", "test")
    monkeypatch.setenv("MINIO_SECRET_KEY", "test")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


@mock_aws
def test_ensure_and_put_json(aws_credentials):
    ensure_bucket("lake")
    put_json("lake", "bronze/test.json", {"ok": True})
    body = boto3.client("s3").get_object(Bucket="lake", Key="bronze/test.json")["Body"].read()
    assert json.loads(body.decode()) == {"ok": True}
