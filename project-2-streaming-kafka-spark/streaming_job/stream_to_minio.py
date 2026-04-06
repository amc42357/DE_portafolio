"""
Spark Structured Streaming: Kafka -> windowed aggregates -> Parquet on MinIO (S3A).
If STREAM_SECONDS > 0, stops after that many seconds (CI/local demos). If STREAM_SECONDS <= 0,
runs until the query is stopped (see docker-compose.longrun.yml).
"""

from __future__ import annotations

import logging
import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, StringType, StructField, StructType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("streaming")


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or str(raw).strip() == "":
        return default
    return int(raw)


def _optional_positive_int(name: str) -> int | None:
    raw = os.environ.get(name)
    if raw is None or str(raw).strip() == "":
        return None
    v = int(raw)
    return v if v > 0 else None


PACKAGES = ",".join(
    [
        "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1",
        "org.apache.hadoop:hadoop-aws:3.3.4",
        "com.amazonaws:aws-java-sdk-bundle:1.12.367",
    ]
)

EVENT_SCHEMA = StructType(
    [
        StructField("event_ts", StringType(), True),
        StructField("city", StringType(), True),
        StructField("lat", DoubleType(), True),
        StructField("lon", DoubleType(), True),
        StructField("temperature_c", DoubleType(), True),
        StructField("humidity_pct", DoubleType(), True),
    ]
)


def build_spark() -> SparkSession:
    endpoint = os.environ.get("MINIO_ENDPOINT", "http://minio:9000")
    key = os.environ.get("MINIO_ACCESS_KEY", "minioadmin")
    secret = os.environ.get("MINIO_SECRET_KEY", "minioadmin")
    shuffle_partitions = _env_int("SPARK_SQL_SHUFFLE_PARTITIONS", 4)

    spark = (
        SparkSession.builder.appName("weather_streaming_agg")
        .master("local[*]")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", str(shuffle_partitions))
        .config("spark.jars.packages", PACKAGES)
        .config("spark.hadoop.fs.s3a.endpoint", endpoint)
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.access.key", key)
        .config("spark.hadoop.fs.s3a.secret.key", secret)
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .config(
            "spark.hadoop.fs.s3a.aws.credentials.provider",
            "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider",
        )
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def ensure_bucket_exists() -> None:
    import boto3
    from botocore.config import Config
    from botocore.exceptions import ClientError

    bucket = os.environ.get("LAKE_BUCKET", "lake-streaming")
    endpoint = os.environ.get("MINIO_ENDPOINT", "http://minio:9000")
    key = os.environ.get("MINIO_ACCESS_KEY", "minioadmin")
    secret = os.environ.get("MINIO_SECRET_KEY", "minioadmin")
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=key,
        aws_secret_access_key=secret,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
        region_name="us-east-1",
    )
    try:
        client.head_bucket(Bucket=bucket)
    except ClientError:
        client.create_bucket(Bucket=bucket)


def main() -> None:
    bootstrap = (os.environ.get("KAFKA_BOOTSTRAP") or "redpanda:29092").strip()
    logger.info("kafka.bootstrap.servers=%r", bootstrap)
    topic = os.environ.get("KAFKA_TOPIC", "weather_samples")
    bucket = os.environ.get("LAKE_BUCKET", "lake-streaming")
    out_prefix = os.environ.get("OUTPUT_PREFIX", "streaming/silver/weather_windows")
    stream_seconds = int(os.environ.get("STREAM_SECONDS", "90"))
    checkpoint = os.environ.get("CHECKPOINT_PATH", "/checkpoint/streaming")
    max_offsets = _optional_positive_int("MAX_OFFSETS_PER_TRIGGER")
    trigger_processing = (os.environ.get("TRIGGER_PROCESSING_TIME") or "15 seconds").strip()

    ensure_bucket_exists()
    spark = build_spark()

    kafka_reader = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", bootstrap)
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .option("failOnDataLoss", "false")
    )
    if max_offsets is not None:
        kafka_reader = kafka_reader.option("maxOffsetsPerTrigger", str(max_offsets))
    raw = kafka_reader.load()

    parsed = (
        raw.selectExpr("CAST(value AS STRING) AS json")
        .select(F.from_json(F.col("json"), EVENT_SCHEMA).alias("data"))
        .select("data.*")
        .withColumn("event_time", F.to_timestamp(F.col("event_ts")))
        .filter(F.col("event_time").isNotNull())
        .withWatermark("event_time", "2 minutes")
    )

    agg = (
        parsed.groupBy(F.window(F.col("event_time"), "1 minutes", "1 minutes"), F.col("city"))
        .agg(
            F.avg("temperature_c").alias("avg_temperature_c"),
            F.max("temperature_c").alias("max_temperature_c"),
            F.count("*").alias("event_count"),
        )
        .select(
            F.col("window.start").alias("window_start"),
            F.col("window.end").alias("window_end"),
            "city",
            "avg_temperature_c",
            "max_temperature_c",
            "event_count",
        )
    )

    path = f"s3a://{bucket}/{out_prefix}"
    if stream_seconds <= 0:
        logger.info(
            "Streaming to %s until stopped (checkpoint=%s, trigger=%s, maxOffsets=%s)",
            path,
            checkpoint,
            trigger_processing,
            max_offsets,
        )
    else:
        logger.info(
            "Streaming to %s for %ss (checkpoint=%s, trigger=%s, maxOffsets=%s)",
            path,
            stream_seconds,
            checkpoint,
            trigger_processing,
            max_offsets,
        )

    query = (
        agg.writeStream.outputMode("append")
        .format("parquet")
        .option("path", path)
        .option("checkpointLocation", checkpoint)
        .trigger(processingTime=trigger_processing)
        .start()
    )

    # PySpark: awaitTermination(timeout_seconds); timeout <= 0 waits indefinitely.
    if stream_seconds <= 0:
        query.awaitTermination()
    else:
        query.awaitTermination(stream_seconds)
    query.stop()
    spark.stop()
    logger.info("Streaming job finished")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("Streaming failed")
        sys.exit(1)
