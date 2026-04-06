# Documentación del portafolio / Portfolio documentation

**EN:** Index of artifacts a **Data Engineer** typically ships with code (adapted to this local repo). Bilingual sections below point to the same files.

**ES:** Índice de artefactos que un **Data Engineer** suele entregar o mantener junto al código (adaptado a este repo local).

## Navegación rápida / Quick links

| Recurso | Contenido |
|---------|-----------|
| [c4-model.md](c4-model.md) | **C4** — contexto del sistema y contenedores (ES/EN) |
| [cloud-adaptation-aws-gcp.md](cloud-adaptation-aws-gcp.md) | Mapeo local → **AWS / GCP** (sin despliegue) |
| [spark-scale-and-tuning.md](spark-scale-and-tuning.md) | Parámetros Spark (P1), escala y límites del portátil |
| [observability-and-lineage.md](observability-and-lineage.md) | Observabilidad local, lineage **dbt**, artefactos CI |
| [adr/README.md](adr/README.md) | **ADR** (Architecture Decision Records) del monorepo |
| [ard/README.md](ard/README.md) | Puntero a `adr` si buscas la carpeta `docs/ard` |
| [data-dictionary.md](data-dictionary.md) | Diccionario / entidades y métricas de demo |
| [runbooks/portfolio-runbook.md](runbooks/portfolio-runbook.md) | Runbook operativo (arranque, verificación, fallos) |
| [security-and-compliance.md](security-and-compliance.md) | Postura de seguridad y datos (ámbito demo) |

**CI (GitHub Actions):** [../.github/workflows/ci.yml](../.github/workflows/ci.yml) — Ruff, `docker compose build` (P1), `docker compose config` (incl. P2 long-run y P4), pytest (P1–P4), `dbt build` y `dbt docs generate` (P3); workflow **manual** opcional para smoke CDC (P4).

## Por proyecto

Cada proyecto incluye:

- **`ARCHITECTURE.md`** — diagrama, decisiones en tabla, SLAs simulados, seguridad.
- **`docs/adr/`** — ADRs concretos de ese proyecto (índice en `README.md` dentro de esa carpeta).

| Proyecto | Arquitectura | ADRs |
|----------|--------------|------|
| P1 Lakehouse | [../project-1-lakehouse-batch/ARCHITECTURE.md](../project-1-lakehouse-batch/ARCHITECTURE.md) | [../project-1-lakehouse-batch/docs/adr/](../project-1-lakehouse-batch/docs/adr/) |
| P2 Streaming | [../project-2-streaming-kafka-spark/ARCHITECTURE.md](../project-2-streaming-kafka-spark/ARCHITECTURE.md) | [../project-2-streaming-kafka-spark/docs/adr/](../project-2-streaming-kafka-spark/docs/adr/) |
| P3 Analytics | [../project-3-dbt-analytics/ARCHITECTURE.md](../project-3-dbt-analytics/ARCHITECTURE.md) | [../project-3-dbt-analytics/docs/adr/](../project-3-dbt-analytics/docs/adr/) |
| P4 CDC | [../project-4-cdc-postgres-debezium/ARCHITECTURE.md](../project-4-cdc-postgres-debezium/ARCHITECTURE.md) | [../project-4-cdc-postgres-debezium/docs/adr/](../project-4-cdc-postgres-debezium/docs/adr/) |
