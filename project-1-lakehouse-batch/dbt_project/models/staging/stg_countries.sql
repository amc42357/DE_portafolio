{{ config(materialized='view') }}

select
    cca2,
    cca3,
    country_common,
    region,
    population,
    dt
from read_parquet('/opt/airflow/data/silver_mirror/dt={{ var("run_dt") }}/dim_country/*.parquet')
