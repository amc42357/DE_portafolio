{{ config(materialized='table') }}

select
    b.brewery_id,
    b.name as brewery_name,
    b.brewery_type,
    b.country as brewery_country_name,
    b.city as brewery_city,
    b.latitude as brewery_lat,
    b.longitude as brewery_lon,
    c.cca2 as country_code,
    c.region as country_region,
    c.population as country_population,
    b.dt
from {{ ref('stg_breweries') }} b
left join {{ ref('stg_countries') }} c
    on lower(trim(b.country)) = lower(trim(c.country_common))
