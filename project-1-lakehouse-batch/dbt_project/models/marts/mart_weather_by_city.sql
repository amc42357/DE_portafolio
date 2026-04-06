{{ config(materialized='table') }}

select
    w.city,
    w.latitude,
    w.longitude,
    w.temperature_c,
    w.humidity_pct,
    w.wind_speed_kmh,
    w.dt
from {{ ref('stg_weather') }} w
