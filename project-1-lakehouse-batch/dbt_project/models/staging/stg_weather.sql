{{ config(materialized='view') }}

select
    city,
    latitude,
    longitude,
    temperature_c,
    humidity_pct,
    wind_speed_kmh,
    dt
from read_parquet('/opt/airflow/data/silver_mirror/dt={{ var("run_dt") }}/weather_obs/*.parquet')
