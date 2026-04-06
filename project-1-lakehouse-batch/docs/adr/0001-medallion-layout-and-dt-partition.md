# ADR 0001 — Capas medallón y partición `dt`

## Estado

Aceptado

## Contexto

Hace falta un patrón claro de zonas de datos y de idempotencia por re-ejecución del DAG sin duplicar datos de forma no controlada.

## Decisión

- **Bronze:** JSON crudo en MinIO con prefijos `source=` y partición **`dt`** (fecha lógica de Airflow).
- **Silver:** Parquet curado por entidad bajo `silver/dt={ds}/<tabla>/`.
- **Gold:** Modelos dbt materializados en DuckDB leyendo un espejo local de Parquet.

## Consecuencias

- Re-ejecutar el mismo `ds` sobrescribe rutas silver para ese día (idempotencia por partición).
- El acoplamiento a `ds` debe documentarse para equipos que migren a `execution_date` en UTC.
