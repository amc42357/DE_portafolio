{{ config(materialized='table') }}

select
    country_code,
    count(*)::bigint as event_rows
from {{ ref('stg_api_events') }}
where country_code is not null
group by 1
