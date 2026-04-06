# Diccionario de datos (portafolio)

Resumen de entidades y campos principales **por proyecto**. En entornos productivos este documento se enlazaría al catálogo de datos (DataHub, Collibra, etc.).

## Proyecto 1 — Lakehouse batch

| Entidad / tabla lógica | Descripción | Clave natural |
|------------------------|-------------|-----------------|
| Bronze `open_meteo` | Respuesta cruda de forecast por ciudad. | Partición `dt` + ciudad |
| Bronze `rest_countries` | Lista de países (API). | — |
| Bronze `open_brewery` | Cervecerías paginadas. | `id` (API) |
| Silver `breweries` | Cervecerías tipadas y deduplicadas. | `brewery_id` |
| Silver `dim_country` | Países con `cca2` no nulo. | `cca2` |
| Silver `weather_obs` | Observación actual por ciudad. | `city`, `dt` |
| Gold `mart_breweries_enriched` | Breweries enriquecidas con país cuando el nombre coincide. | `brewery_id` |

## Proyecto 2 — Streaming

| Entidad / salida | Descripción |
|------------------|-------------|
| Topic `weather_samples` | Eventos JSON: `event_ts`, `city`, `lat`, `lon`, `temperature_c`, `humidity_pct`. |
| Parquet agregado | Ventanas por ciudad: `window_start`, `window_end`, `avg_temperature_c`, `max_temperature_c`, `event_count`. |

## Proyecto 3 — Analytics

| Modelo dbt | Descripción | Clave |
|------------|-------------|-------|
| `stg_api_events` | Vista sobre todos los Parquet en `data/raw/*.parquet`. | — |
| `fct_api_events_incremental` | Hechos incrementales. | `event_id` |
| `dim_country_from_events` | Agregado por `country_code` desde staging. | `country_code` |

## Métricas de negocio (demo)

| Métrica | Definición | Proyecto |
|---------|------------|----------|
| `event_count` (streaming) | Conteo de eventos por ventana y ciudad. | P2 |
| `metric_value` (analytics) | Valor sintético gaussiano por evento. | P3 |
| `avg_temperature_c` | Media de temperatura en la ventana. | P2 |
