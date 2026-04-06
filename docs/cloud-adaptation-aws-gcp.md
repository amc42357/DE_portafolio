# Adaptación a AWS y GCP / Cloud adaptation (AWS and GCP)

**EN:** This document maps local components in this repo to typical managed services on **AWS** and **GCP**. It does not replace architecture decisions for a real account (VPC, IAM, data residency, FinOps).

**ES:** Este documento mapea los componentes locales del repositorio a servicios gestionados típicos en **AWS** y **GCP**. No sustituye decisiones de arquitectura para una cuenta real (VPC, IAM, residencia de datos, FinOps).

---

## Mapeo por componente / Component mapping

| Local (repo) | AWS (ejemplos) | GCP (ejemplos) |
|--------------|----------------|----------------|
| MinIO (S3 API) | Amazon **S3** | **Cloud Storage** (GCS) |
| Apache Airflow (Docker) | **MWAA** (Managed Workflows for Apache Airflow) | **Cloud Composer** |
| PySpark batch (en worker) | **EMR** (Spark on EMR), **Glue** (Spark jobs) | **Dataproc** (Spark) |
| Redpanda (Kafka API) | **MSK** (Managed Streaming for Kafka), **Amazon MQ** (si aplica) | **Managed Service for Apache Kafka**, **Pub/Sub** (modelo distinto; requiere adaptación) |
| Spark Structured Streaming | EMR con streaming, **Glue** streaming, **Kinesis Data Analytics** (según diseño) | Dataproc streaming, **Dataflow** (modelo distinto) |
| DuckDB (demo P1/P3) | **Redshift**, **Athena** + tablas **Iceberg** en S3, **RDS** + cargas | **BigQuery**, **BigLake** sobre GCS |
| Postgres (metadata Airflow) | **RDS PostgreSQL**, **Aurora** | **Cloud SQL** (PostgreSQL) |
| Postgres OLTP + CDC (P4) | **Aurora** / **RDS** como origen; **MSK** + **MSK Connect** (Debezium), o **DMS** según diseño | **Cloud SQL** + conectores gestionados o **Datastream** (modelo distinto; requiere adaptación) |
| Kafka Connect / Debezium (P4) | **MSK Connect**, self-managed Connect en **EC2/ECS** | Connect en **GKE** / **Cloud Run** (según requisitos) |
| Great Expectations / dbt tests | Mismas herramientas; artefactos en S3/GCS, ejecución en orquestador o CI | Igual; artefactos en GCS |

---

## Qué se reutiliza sin cambios / What transfers with minimal change

**ES**

- Contratos **dbt** (SQL, `schema.yml`, tests) y la lógica de capas **bronze / silver / gold** (nombres pueden alinearse al data mesh interno).
- **Great Expectations** como definición de expectativas (hay que apuntar el contexto de datos al almacenamiento cloud).
- Patrones de **Spark** (lectura/escritura Parquet) cambiando el **filesystem** de `s3a://`/`wasb` según proveedor y credenciales.
- Semántica del **streaming** (watermark, ventanas) en Spark; el broker pasa a ser gestionado.

**EN**

- **dbt** contracts (SQL, `schema.yml`, tests) and bronze/silver/gold layering logic.
- **Great Expectations** suites (repoint data context to cloud storage).
- **Spark** patterns for Parquet; swap in cloud credentials and URIs (`s3://`, `gs://`).
- **Streaming** semantics (watermark, windows); broker becomes managed.

---

## Qué cambia en serio / What changes materially

**ES**

- **Credenciales:** IAM roles (AWS) o service accounts (GCP) en lugar de claves en `docker-compose`.
- **Red:** VPC, subredes privadas, endpoints para S3/GCS, seguridad de grupos y políticas de bucket.
- **Escala:** tamaño de cluster Spark, particiones Kafka, throughput de ingest; no el `local[*]` del portátil.
- **Orquestación:** el DAG de P1 hoy es **manual** para demos; en producción: **schedule**, **SLAs**, alertas y políticas de reintento.
- **Coste:** almacenamiento + cómpute bajo demanda + **streaming 24/7** (MSK/Pub/Sub/Kafka) suele dominar frente a un batch diario.

**EN**

- **Credentials:** IAM roles or GCP service accounts instead of compose secrets.
- **Network:** VPC, private subnets, endpoints, bucket policies.
- **Scale:** Spark executors, Kafka partitions, ingest throughput.
- **Orchestration:** move from manual triggers to schedules, SLAs, and alerting.
- **Cost:** storage, orchestrated compute, and always-on streaming often exceed a daily batch POC.

---

## Coste — orden de magnitud (sin cifras) / Cost — order of magnitude (no numbers)

**ES:** Un POC de equipo pequeño suele optimizar **simplicidad** (un bucket, un cluster pequeño, Airflow gestionado). Producción añade **alta disponibilidad**, **backup**, **entornos múltiples** y **observabilidad** — factores que multiplican coste y operación. No incluyas cifras inventadas en documentación; usa la calculadora oficial del proveedor con supuestos documentados.

**EN:** A small-team POC optimizes for simplicity (one bucket, small cluster, managed Airflow). Production adds HA, backups, multiple environments, and observability — all of which increase cost and ops load. Avoid invented numbers; use the vendor pricing calculator with explicit assumptions.

---

## Enlaces / Links

- Modelo C4: [c4-model.md](c4-model.md)
- Observabilidad: [observability-and-lineage.md](observability-and-lineage.md)
