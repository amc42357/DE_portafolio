# ADR 0003 — Parquet ahora; Delta Lake / Apache Iceberg después

## Estado

Aceptado

## Contexto

**ES:** Las capas silver y la salida streaming escriben **Apache Parquet** sobre almacenamiento objeto (MinIO local, migrable a S3/GCS). El portafolio prioriza **portabilidad**, **simplicidad de arranque** y **compatibilidad** con PySpark y DuckDB sin dependencias extra de JVM o metastores para formatos de tabla.

**EN:** Silver layers and streaming output use **Apache Parquet** on object storage (local MinIO, migratable to S3/GCS). The portfolio prioritizes **portability**, **simple bootstrap**, and **compatibility** with PySpark and DuckDB without extra JVM/table-format metastore complexity.

## Decisión

Mantener **Parquet** como formato de ficheros analíticos en este repositorio. No introducir **Delta Lake** ni **Iceberg** en el código de demo hasta que exista un requisito explícito (p. ej. ACID multi-writer, time travel operativo, evolución de esquema gobernada en producción).

## Consecuencias

- **Positivas:** Menor superficie de configuración; mismos patrones `read_parquet` / `write` en Spark y dbt/DuckDB; CI más rápida.
- **Negativas:** Sin transacciones ni “upsert” nativo a nivel de tabla; duplicados o reprocesos deben gestionarse por diseño (particiones, idempotencia downstream, compaction manual).

## Evolución hacia Delta o Iceberg

**ES:** En **AWS**, **Delta** sobre S3 con Glue/EMR es un camino frecuente. En **GCP**, **Iceberg** con **BigLake** o tablas en **BigQuery** permite gobierno y federación. La lógica de negocio (SQL dbt, transformaciones Spark) puede mantenerse si se sustituye la capa de escritura y el catálogo; no obliga a reescribir todo el pipeline desde cero.

**EN:** On **AWS**, **Delta** on S3 with Glue/EMR is common. On **GCP**, **Iceberg** with **BigLake** or **BigQuery** supports governance and federation. Business logic (dbt SQL, Spark transforms) can often remain if you swap the storage writer and catalog integration.

## Enlaces

- Adaptación cloud: [../cloud-adaptation-aws-gcp.md](../cloud-adaptation-aws-gcp.md)
