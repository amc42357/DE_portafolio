# Observabilidad y lineage / Observability and lineage

**EN:** How to observe and trace data flows in this **local** portfolio, and how that story extends toward **cloud** catalogs and lineage systems — without deploying extra services in the repo.

**ES:** Cómo observar y trazar flujos de datos en este portafolio **local**, y cómo ese relato se extiende hacia catálogos y lineage en **nube** — sin desplegar servicios extra en el repositorio.

---

## Local y demo / Local and demo

### Proyecto 1 — Lakehouse batch

**ES:** **Airflow** UI y logs de tareas (scheduler/worker); **Great Expectations** deja validaciones en código y salidas bajo `great_expectations/` según configuración; **dbt** `run`/`test` en el DAG. **MinIO** consola para inspeccionar prefijos bronze/silver.

**EN:** **Airflow** UI and task logs; **Great Expectations** validations in code and configured outputs; **dbt** `run`/`test` in the DAG. **MinIO** console for bronze/silver prefixes.

### Proyecto 2 — Streaming

**ES:** Alineado con el README del proyecto: logs del **productor** (HTTP/Kafka), logs de **Spark** (micro-batches), **checkpoint** en volumen para recuperación. No hay Grafana embebido en el compose.

**EN:** As per project README: **producer** logs, **Spark** micro-batch logs, **checkpoint** volume for recovery. No embedded Grafana in compose.

### Proyecto 3 — dbt

**ES:** `dbt build` / `dbt test`; `dbt docs generate` + `dbt docs serve` para documentación y grafo de dependencias entre modelos.

**EN:** `dbt build` / `dbt test`; `dbt docs generate` + `dbt docs serve` for docs and model dependency graph.

---

## Lineage / Lineage

**ES:** En P3, el **manifest** de dbt (`target/manifest.json` tras `dbt docs generate` o `dbt compile`) es la **fuente de verdad** del grafo de modelos, tests y exposiciones. En equipos reales suele integrarse con:

- **OpenLineage** (eventos de job → metadatos estándar),
- **DataHub**, **Collibra**, **Unity Catalog**, etc.

Este repo **no** levanta DataHub; la mención es el siguiente paso natural al mover artefactos a CI/CD y a almacenamiento cloud.

**EN:** In P3, dbt’s **manifest** is the source of truth for the model graph. Production teams often integrate **OpenLineage** and catalogs (**DataHub**, etc.). This repo does not run a catalog service.

---

## CI — artefactos / CI artifacts

**EN:** The GitHub Actions workflow can run `dbt docs generate` and upload the `target/` directory (including `manifest.json` and `catalog.json`) as a **workflow artifact** for reviewers — see `.github/workflows/ci.yml`.

**ES:** El workflow de GitHub Actions puede ejecutar `dbt docs generate` y subir `target/` (incl. `manifest.json` y `catalog.json`) como **artefacto** para revisores — ver `.github/workflows/ci.yml`.

---

## Enlaces / Links

- Runbook: [runbooks/portfolio-runbook.md](runbooks/portfolio-runbook.md)
- Adaptación cloud: [cloud-adaptation-aws-gcp.md](cloud-adaptation-aws-gcp.md)
