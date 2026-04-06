{{ config(materialized='view') }}

select
    brewery_id,
    name,
    brewery_type,
    country,
    city,
    latitude,
    longitude,
    dt
from read_parquet('/opt/airflow/data/silver_mirror/dt={{ var("run_dt") }}/breweries/*.parquet')
