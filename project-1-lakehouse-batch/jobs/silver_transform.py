from __future__ import annotations

import logging
import os
import sys
from typing import Any

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _spark_session() -> tuple[SparkSession, str]:
    bucket = os.environ.get("LAKE_BUCKET", "lake")
    endpoint = os.environ.get("MINIO_ENDPOINT", "http://minio:9000")
    key = os.environ.get("MINIO_ACCESS_KEY", "minioadmin")
    secret = os.environ.get("MINIO_SECRET_KEY", "minioadmin")

    packages = "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.367"

    shuffle_partitions = _env_int("SPARK_SQL_SHUFFLE_PARTITIONS", 4)
    aqe_enabled = _env_bool("SPARK_SQL_ADAPTIVE_ENABLED", True)
    aqe_coalesce = _env_bool("SPARK_SQL_ADAPTIVE_COALESCE_PARTITIONS_ENABLED", True)

    spark = (
        SparkSession.builder.appName("silver_transform")
        .master("local[*]")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", str(shuffle_partitions))
        .config("spark.sql.adaptive.enabled", str(aqe_enabled).lower())
        .config(
            "spark.sql.adaptive.coalescePartitions.enabled",
            str(aqe_coalesce).lower(),
        )
        .config("spark.jars.packages", packages)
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
    return spark, bucket


def _read_bronze_json(spark: SparkSession, path: str) -> DataFrame:
    return spark.read.option("multiLine", "true").option("mode", "PERMISSIVE").json(path)


def run_silver_for_date(ds: str) -> dict[str, Any]:
    spark, bucket = _spark_session()
    try:
        base_bronze = f"s3a://{bucket}/bronze"
        meteo_path = f"{base_bronze}/source=open_meteo/dt={ds}/data.json"
        countries_path = f"{base_bronze}/source=rest_countries/dt={ds}/data.json"
        brew_path = f"{base_bronze}/source=open_brewery/dt={ds}/data.json"

        meteo_raw = _read_bronze_json(spark, meteo_path)
        current = F.col("response").getField("current")
        meteo = meteo_raw.select(
            F.col("city").alias("city"),
            F.col("lat").cast("double").alias("latitude"),
            F.col("lon").cast("double").alias("longitude"),
            current.getField("temperature_2m").cast("double").alias("temperature_c"),
            current.getField("relative_humidity_2m").cast("double").alias("humidity_pct"),
            current.getField("wind_speed_10m").cast("double").alias("wind_speed_kmh"),
            F.lit(ds).alias("dt"),
        )

        countries_raw = _read_bronze_json(spark, countries_path)
        name = F.col("name")
        countries = (
            countries_raw.select(
                F.col("cca2").alias("cca2"),
                F.col("cca3").alias("cca3"),
                name.getField("common").alias("country_common"),
                F.col("region").alias("region"),
                F.col("population").cast("long").alias("population"),
                F.lit(ds).alias("dt"),
            )
            .filter(F.col("cca2").isNotNull() & (F.trim(F.col("cca2")) != ""))
            .dropDuplicates(["cca2"])
        )

        brew_raw = _read_bronze_json(spark, brew_path)
        breweries = (
            brew_raw.select(
                F.col("id").cast("string").alias("brewery_id"),
                F.col("name").cast("string").alias("name"),
                F.col("brewery_type").cast("string").alias("brewery_type"),
                F.col("country").cast("string").alias("country"),
                F.col("city").cast("string").alias("city"),
                F.col("latitude").cast("double").alias("latitude"),
                F.col("longitude").cast("double").alias("longitude"),
                F.lit(ds).alias("dt"),
            )
            .filter(F.col("id").isNotNull())
            .dropDuplicates(["brewery_id"])
        )

        silver_base = f"s3a://{bucket}/silver/dt={ds}"
        for df, name in (
            (breweries, "breweries"),
            (countries, "dim_country"),
            (meteo, "weather_obs"),
        ):
            path = f"{silver_base}/{name}"
            df.coalesce(1).write.mode("overwrite").parquet(path)

        counts = {
            "breweries": breweries.count(),
            "dim_country": countries.count(),
            "weather_obs": meteo.count(),
        }
        logger.info("Silver written for dt=%s: %s", ds, counts)
        return counts
    finally:
        spark.stop()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    ds = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("DS", "1970-01-01")
    run_silver_for_date(ds)


if __name__ == "__main__":
    main()
