{{ config(materialized='view') }}

select
    event_id::bigint as event_id,
    cast(event_ts as timestamp) as event_ts,
    metric_value::double as metric_value,
    country_code::varchar as country_code,
    filename::varchar as source_file
from read_parquet('{{ env_var("DBT_RAW_PARQUET_GLOB", "/work/data/raw/*.parquet") }}', filename = true)
