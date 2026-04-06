# Data Engineering Portfolio (local) / Portafolio Data Engineering (local)

[![CI](https://github.com/amc42357/DE_portafolio/actions/workflows/ci.yml/badge.svg)](https://github.com/amc42357/DE_portafolio/actions/workflows/ci.yml)

Workflow: [.github/workflows/ci.yml](.github/workflows/ci.yml).

---

## English

### What this is

A **monorepo** of **four** reproducible projects using **Docker Compose** on your laptop. It targets a **Senior Data Engineer** profile: bronze/silver/gold layers, PySpark, Airflow, dbt, data quality (Great Expectations), **Kafka-compatible** streaming (Redpanda), and **OLTP → CDC** (PostgreSQL + Debezium).

**Primary goal:** prove the implementation runs **locally**. For AWS/GCP mapping, see [docs/cloud-adaptation-aws-gcp.md](docs/cloud-adaptation-aws-gcp.md).

### Tech stack (high level)

| Area | Technologies |
|------|----------------|
| Orchestration | Apache Airflow (Project 1) |
| Processing | PySpark batch, Spark Structured Streaming |
| Storage | MinIO (S3 API), Parquet, DuckDB |
| Transform / quality | dbt, Great Expectations |
| Streaming broker | Redpanda (Kafka API) |
| OLTP + CDC | PostgreSQL, Debezium (Kafka Connect), Redpanda |

### How to run (entry points)

| Project | Folder | README |
|---------|--------|--------|
| Lakehouse batch | [project-1-lakehouse-batch](project-1-lakehouse-batch/) | [README](project-1-lakehouse-batch/README.md) |
| Streaming | [project-2-streaming-kafka-spark](project-2-streaming-kafka-spark/) | [README](project-2-streaming-kafka-spark/README.md) |
| dbt analytics | [project-3-dbt-analytics](project-3-dbt-analytics/) | [README](project-3-dbt-analytics/README.md) |
| CDC (Postgres → Kafka) | [project-4-cdc-postgres-debezium](project-4-cdc-postgres-debezium/) | [README](project-4-cdc-postgres-debezium/README.md) |

### Requirements

| Resource | Minimum recommended |
|----------|---------------------|
| Docker Desktop | 4.x+ with Compose V2 |
| RAM | **8 GB** assigned to Docker (**16 GB** if you run everything, including Project 4 + long-running streaming) |
| Disk | ~5 GB images + layers |

### Demo (about 2 minutes)

1. **P1:** `cd project-1-lakehouse-batch`, `docker compose up -d`, open Airflow, trigger DAG `lakehouse_batch_v1`, confirm MinIO buckets and `mart.duckdb` (see project README).
2. **P2:** `cd project-2-streaming-kafka-spark`, `docker compose up --abort-on-container-exit streaming`, confirm Parquet under the streaming prefix in MinIO.
3. **P3:** `cd project-3-dbt-analytics`, run `bootstrap_data.py` then `dbt build` (Docker or local — see project README).

### Architecture docs

- **C4 model:** [docs/c4-model.md](docs/c4-model.md)
- **Spark scale & tuning (P1):** [docs/spark-scale-and-tuning.md](docs/spark-scale-and-tuning.md)
- **Observability & lineage:** [docs/observability-and-lineage.md](docs/observability-and-lineage.md)
- **Index:** [docs/README.md](docs/README.md)

### Continuous integration

On every push/PR to `main`/`master`, GitHub Actions runs **Ruff** (lint + format check), **`docker compose build`** for Project 1 (Airflow image), **`docker compose config`** for all projects (including P2 long-run merge and P4), **pytest** (P1, P2, P3 bootstrap tests, and P4 compile checks), then **dbt build** and **dbt docs generate** for P3 — see [.github/workflows/ci.yml](.github/workflows/ci.yml). A **manual** workflow (**Actions → CI → Run workflow**) runs an optional **CDC stack smoke** job (Project 4). This complements but does not replace a full local Docker demo.

### Pre-commit (lint, format, commit messages)

```bash
pip install pre-commit
pre-commit install
pre-commit install --hook-type commit-msg
pre-commit run --all-files   # optional first-time fix
```

Hooks: trailing whitespace, YAML/TOML checks, **Ruff** (lint + format with autofix), and **Conventional Commits** on `commit-msg` (e.g. `feat:`, `fix:`, `chore:`). Config: [.pre-commit-config.yaml](.pre-commit-config.yaml).

### License

[MIT](LICENSE).

---

## Español

Monorepo con **cuatro proyectos** reproducibles en tu máquina con Docker Compose. Pensado para un perfil **Senior Data Engineer**: capas bronze/silver/gold, PySpark, Airflow, dbt, calidad de datos, streaming compatible con Kafka y **CDC** desde Postgres.

**Objetivo principal:** demostrar que la implementación **funciona en local**. Para el mapeo a AWS/GCP, ver [docs/cloud-adaptation-aws-gcp.md](docs/cloud-adaptation-aws-gcp.md).

## Requisitos

| Recurso | Mínimo recomendado |
|--------|---------------------|
| Docker Desktop | 4.x+ con Compose V2 |
| RAM | **8 GB** asignados a Docker (**16 GB** mejor si levantas todo, incluido P4 y streaming largo) |
| Disco | ~5 GB imágenes + capas |

## Proyectos

| Carpeta | Descripción | Stack principal |
|---------|-------------|-----------------|
| [project-1-lakehouse-batch](project-1-lakehouse-batch/) | Lakehouse batch end-to-end | Airflow, PySpark, MinIO, Great Expectations, dbt + DuckDB |
| [project-2-streaming-kafka-spark](project-2-streaming-kafka-spark/) | Agregación en ventana sobre eventos | Redpanda, Spark Structured Streaming, MinIO |
| [project-3-dbt-analytics](project-3-dbt-analytics/) | Analytics engineering (incremental + tests) | dbt, DuckDB, MinIO (opcional) |
| [project-4-cdc-postgres-debezium](project-4-cdc-postgres-debezium/) | OLTP + CDC a Kafka | Postgres, Debezium Connect, Redpanda |

## APIs de datos (sin login)

- [Open-Meteo](https://open-meteo.com/) — clima por coordenadas
- [REST Countries](https://restcountries.com/) — dimensión países
- [Open Brewery DB](https://openbrewerydb.org/) — cervecerías (paginado)

## Documentación de arquitectura y entregables DE

- **Índice general:** [docs/README.md](docs/README.md)
- **Modelo C4:** [docs/c4-model.md](docs/c4-model.md)
- **Observabilidad y lineage:** [docs/observability-and-lineage.md](docs/observability-and-lineage.md)
- **Adaptación AWS/GCP:** [docs/cloud-adaptation-aws-gcp.md](docs/cloud-adaptation-aws-gcp.md)
- **Spark escala/tuning (P1):** [docs/spark-scale-and-tuning.md](docs/spark-scale-and-tuning.md)
- **Decisiones de arquitectura (ADR):** [docs/adr/README.md](docs/adr/README.md) — también existe [docs/ard/](docs/ard/) como alias hacia la misma convención.
- **Diccionario de datos, runbook y seguridad (demo):** carpeta [docs/](docs/)

Cada proyecto tiene su propio **`ARCHITECTURE.md`** y carpeta **`docs/adr/`** con ADRs numerados.

## Demo (unos 2 minutos)

1. Levantar **proyecto 1** y ejecutar el DAG completo (genera Parquet en MinIO y gold en DuckDB).
2. Levantar **proyecto 2** para demostración de streaming (independiente).
3. **Proyecto 3:** semillas con `bootstrap_data.py` y `dbt build` (ver README del proyecto).

## Integración continua (CI)

En cada push o PR a `main`/`master`, GitHub Actions ejecuta **Ruff**, **`docker compose build`** del Proyecto 1, **`docker compose config`** en todos los proyectos (incl. merge long-run de P2 y P4), **pytest** (P1, P2, P3 y comprobaciones del P4), y **dbt build** + **dbt docs generate** en P3. Un workflow **manual** (**Actions → CI → Run workflow**) puede ejecutar el **smoke del stack CDC** (P4). Detalle: [.github/workflows/ci.yml](.github/workflows/ci.yml).

**Pre-commit** (mismo bloque que en la sección en inglés): `pip install pre-commit`, `pre-commit install`, `pre-commit install --hook-type commit-msg` — Ruff con autofix, comprobaciones de archivos y **Conventional Commits** en los mensajes. Config: [.pre-commit-config.yaml](.pre-commit-config.yaml).

## Orden sugerido

1. Levantar **proyecto 1** y ejecutar el DAG completo (genera Parquet en MinIO y gold en DuckDB).
2. Levantar **proyecto 2** para demostración de streaming (independiente).
3. **Proyecto 3**: puede apuntar a datos de P1 o usar el script de semillas incluido.

## Verificación rápida

```bash
# Por proyecto
cd project-1-lakehouse-batch && docker compose config
cd ../project-2-streaming-kafka-spark && docker compose config
cd ../project-3-dbt-analytics && docker compose config
cd ../project-4-cdc-postgres-debezium && docker compose config
```

**Comprobado en entorno de desarrollo:** `docker compose config` en los tres proyectos; `pytest` en P1 (con venv Python 3.12+); `docker compose build` en P1; `docker compose run … dbt build` en P3; `docker compose up --abort-on-container-exit streaming` en P2 (Spark escribe Parquet en MinIO y termina en ~90s).

Detalles de smoke tests y credenciales por defecto están en el `README.md` de cada proyecto.

## Licencia

[MIT](LICENSE) — uso educativo / portafolio personal.
