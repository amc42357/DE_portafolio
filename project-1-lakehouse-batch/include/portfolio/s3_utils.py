from __future__ import annotations

import json
import os
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError


def get_s3_client():
    # MINIO_ENDPOINT is set in Docker Compose; omit on host so moto/tests use default AWS endpoint.
    endpoint = os.environ.get("MINIO_ENDPOINT")
    key = os.environ.get("MINIO_ACCESS_KEY", "minioadmin")
    secret = os.environ.get("MINIO_SECRET_KEY", "minioadmin")
    kwargs: dict = dict(
        aws_access_key_id=key,
        aws_secret_access_key=secret,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
        region_name="us-east-1",
    )
    if endpoint:
        kwargs["endpoint_url"] = endpoint
    return boto3.client("s3", **kwargs)


def ensure_bucket(bucket: str) -> None:
    client = get_s3_client()
    try:
        client.head_bucket(Bucket=bucket)
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code", "")
        if code in ("404", "NoSuchBucket", "403"):
            client.create_bucket(Bucket=bucket)
        else:
            raise


def put_json(bucket: str, key: str, payload: Any) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    get_s3_client().put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/json")


def download_prefix_to_local(bucket: str, prefix: str, local_dir: str) -> list[str]:
    """Download all objects under prefix into local_dir preserving relative paths."""
    import os

    client = get_s3_client()
    os.makedirs(local_dir, exist_ok=True)
    keys: list[str] = []
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for obj in page.get("Contents", []) or []:
            key = obj["Key"]
            if key.endswith("/"):
                continue
            rel = key[len(prefix) :].lstrip("/") if prefix else key
            dest = os.path.join(local_dir, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            client.download_file(bucket, key, dest)
            keys.append(key)
    return keys
