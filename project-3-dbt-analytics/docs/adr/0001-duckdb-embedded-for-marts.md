# ADR 0001 — DuckDB embebido para capa analítica

## Estado

Aceptado

## Contexto

El proyecto 3 debe demostrar modelado dbt, tests y documentación sin imponer un warehouse gestionado (Snowflake, BigQuery, etc.) ni coste recurrente.

## Decisión

Usar el adaptador **dbt-duckdb** con un único archivo de base `data/analytics.duckdb` montado desde el host vía volumen Docker.

## Consecuencias

- Excelente para portafolio y tests rápidos; no representa límites de concurrencia ni gobernanza de un warehouse multi-equipo.
