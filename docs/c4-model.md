# Modelo C4 — Portafolio Data Engineering (local)

**EN:** C4-style views of this monorepo: system context (C1) and software containers (C2). Detailed flowcharts per project remain in each `ARCHITECTURE.md`.

**ES:** Vistas estilo C4 del monorepo: contexto del sistema (C1) y contenedores de software (C2). Los diagramas de flujo detallados siguen en cada `ARCHITECTURE.md`.

---

## C1 — Contexto del sistema / System context

**ES:** Un ingeniero de datos (o un revisor técnico) usa el portafolio en su máquina. Los sistemas externos incluyen APIs públicas sin autenticación y, en el Proyecto 4, una base **OLTP** Postgres local para CDC; el almacenamiento “cloud” aparece como destino futuro al migrar MinIO a S3/GCS.

**EN:** A data engineer (or technical reviewer) runs the portfolio locally. External systems include public HTTP APIs and, in Project 4, a local **OLTP** Postgres database for CDC; cloud storage represents the future target when replacing MinIO with S3 or GCS.

```mermaid
flowchart TB
  personDE["Person: DataEngineer_or_Reviewer"]
  portfolio["SoftwareSystem: Local_Data_Portfolio"]
  apis["External: Public_HTTP_APIs"]
  futureCloud["External: Cloud_Object_Storage_S3_or_GCS"]

  personDE -->|"develops_runs_demonstrates"| portfolio
  portfolio -->|"HTTPS_ingest"| apis
  portfolio -.->|"future_migration"| futureCloud
```

**Leyenda / Legend**

| Símbolo | ES | EN |
|---------|----|----|
| Person | Rol humano | Human role |
| SoftwareSystem | Monorepo Docker local | Local Docker monorepo |
| External | APIs o nube fuera del repo | APIs or cloud outside the repo |

---

## C2 — Contenedores / Containers

**ES:** Cuatro proyectos desacoplados (`docker compose` por carpeta). Cada bloque es un conjunto de procesos contenedorizados o artefactos locales descritos en el README del proyecto.

**EN:** Four decoupled projects (one `docker compose` per folder). Each block is a set of containerized processes or local artifacts as described in the project README.

```mermaid
flowchart TB
  subgraph p1 [P1_lakehouse_batch]
    AF[Airflow_LocalExecutor]
    SP[PySpark_worker]
    M1[(MinIO)]
    DK1[(DuckDB_mart)]
  end

  subgraph p2 [P2_streaming]
    PR[Python_producer]
    RP[Redpanda]
    SS[Spark_Structured_Streaming]
    M2[(MinIO)]
  end

  subgraph p3 [P3_dbt_analytics]
    DBT[dbt_DuckDB]
    PQ[Parquet_seeds]
    DK2[(analytics_duckdb)]
  end

  subgraph p4 [P4_cdc]
    PG4[(Postgres_OLTP)]
    KC[Kafka_Connect_Debezium]
    RP4[Redpanda]
    C4[Consumer_demo]
  end

  AF --> M1
  SP --> M1
  AF --> DK1
  PR --> RP --> SS --> M2
  PQ --> DBT --> DK2
  PG4 --> KC --> RP4 --> C4
```

**Mapeo carpeta → contenedores / Folder to containers**

| Carpeta | Contenedores lógicos (ES) | Logical containers (EN) |
|---------|---------------------------|-------------------------|
| `project-1-lakehouse-batch/` | Airflow (scheduler/web/worker), Postgres metadata, Spark en tareas, MinIO, volumen DuckDB | Airflow stack, Postgres metadata, Spark-on-task, MinIO, DuckDB volume |
| `project-2-streaming-kafka-spark/` | Productor Python, Redpanda, job Spark streaming, MinIO, checkpoint | Python producer, Redpanda, Spark streaming job, MinIO, checkpoint volume |
| `project-3-dbt-analytics/` | Imagen `dbt` + DuckDB embebido, datos `data/raw/` | `dbt` image + embedded DuckDB, `data/raw/` |
| `project-4-cdc-postgres-debezium/` | Postgres OLTP, Kafka Connect + Debezium, Redpanda, consumidor opcional | Postgres, Debezium Connect, Redpanda, optional Python consumer |

---

## Enlaces / Links

- Índice documentación: [README.md](README.md)
- Adaptación cloud: [cloud-adaptation-aws-gcp.md](cloud-adaptation-aws-gcp.md)
