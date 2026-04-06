# ADR 0002 — Espejo local de Parquet para DuckDB (dbt)

## Estado

Aceptado

## Contexto

dbt con DuckDB debe leer Parquet de forma fiable dentro del contenedor Airflow. Configurar DuckDB con credenciales S3/MinIO añade superficie (httpfs, endpoints, secretos).

## Decisión

Tras escribir silver en MinIO, una tarea **sincroniza** el prefijo `silver/dt=...` a `/opt/airflow/data/silver_mirror/` y dbt usa `read_parquet` sobre rutas locales montadas en el host.

## Consecuencias

- **Positivas:** Menos dependencias en tiempo de build dbt; depuración simple con archivos en disco.
- **Negativas:** Duplicación de almacenamiento; en producción se valoraría leer directamente del lago o una capa de tabla externa gestionada.
