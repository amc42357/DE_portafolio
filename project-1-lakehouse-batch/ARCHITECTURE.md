# Arquitectura — Proyecto 1

## Diagrama

```mermaid
flowchart TB
  subgraph sources [APIs publicas]
    OM[Open-Meteo]
    RC[REST Countries]
    OB[Open Brewery DB]
  end
  subgraph airflow [Airflow LocalExecutor]
    B[Bronze JSON a MinIO]
    S[PySpark Silver Parquet]
    SY[Sync a volumen local]
    GE[Great Expectations]
    D[dbt run y test]
  end
  MN[(MinIO S3)]
  DD[(DuckDB mart.duckdb)]
  sources --> B --> MN
  B --> S --> MN
  S --> SY
  SY --> GE
  SY --> D --> DD
```

## Decisiones

| Decisión | Motivo |
|----------|--------|
| MinIO en lugar de AWS S3 | Costo cero y mismo protocolo S3A en Spark. |
| Spark `local[*]` dentro del worker Airflow | Un solo `docker compose up` sin cluster YARN/K8s. |
| Mirror local de silver antes de dbt | DuckDB lee `read_parquet` desde filesystem sin depender de extensión httpfs/S3 en el contenedor dbt. |
| Great Expectations vía `PandasDataset` | API estable en 0.18.x y validaciones legibles en código. |
| DAG sin `schedule` | Facilita demos manuales; en producción se usaría SLA diario. |

## SLAs simulados

| Capa | Latencia objetivo (demo) | Recuperación |
|------|---------------------------|--------------|
| Bronze | &lt; 5 min por corrida | Reintento Airflow en extractores HTTP. |
| Silver | &lt; 10 min | Re-ejecutar tarea PySpark para el mismo `ds`. |
| Gold dbt | &lt; 2 min | `dbt run` idempotente por `run_dt`. |

## Seguridad

Credenciales MinIO y Airflow son **solo para desarrollo local**. No reutilizar en entornos reales.

## Documentación relacionada

- Modelo **C4** (contexto y contenedores): [../../docs/c4-model.md](../../docs/c4-model.md).
- [docs/adr/](docs/adr/) — ADRs específicos del proyecto.
- Documentación transversal del monorepo: [../../docs/README.md](../../docs/README.md).
