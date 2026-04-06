{{ config(
    materialized='incremental',
    unique_key='event_id',
) }}

select
    event_id,
    event_ts,
    metric_value,
    country_code,
    {{ safe_filename('source_file') }} as source_batch
from {{ ref('stg_api_events') }}

{% if is_incremental() %}
where event_ts > (select coalesce(max(event_ts), timestamp '1970-01-01') from {{ this }})
{% endif %}
