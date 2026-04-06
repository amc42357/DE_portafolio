# Arquitectura — Proyecto 3 (analytics engineering)

## Diagrama

```mermaid
flowchart TB
  subgraph sources [Fuentes]
    PQ[Parquet local data/raw]
    GEN[Script bootstrap_data.py]
  end
  subgraph transform [Transformacion]
    DBT[dbt + DuckDB]
    STG[Staging views]
    MART[Marts tabular e incremental]
  end
  subgraph out [Salida]
    DUCK[(analytics.duckdb)]
    DOC[dbt docs y exposures]
  end
  GEN --> PQ
  PQ --> STG --> MART --> DUCK
  DBT --> DOC
```

## Flujo de datos

1. **Origen:** archivos Parquet bajo `data/raw/` (generados por el script de semillas o, opcionalmente, copiados desde el Proyecto 1).
2. **Staging:** vistas DuckDB que leen con `read_parquet` y exponen columnas tipadas.
3. **Marts:** tablas derivadas; el hecho principal usa materialización **incremental** filtrada por `event_ts` para cargas batch posteriores.
4. **Consumo:** archivo DuckDB en el volumen montado; documentación y **exposures** en dbt para trazabilidad hacia consumo (BI, dashboards).

## Decisiones

| Decisión | Motivo |
|----------|--------|
| DuckDB embebido | Sin servidor de base de datos extra; ideal para portafolio y CI rápida. |
| Parquet como capa “raw” local | Contrato claro con analítica sin depender de MinIO en el compose mínimo. |
| Incremental por `event_ts` | Demuestra patrón de cargas acumulativas sin full-refresh diario. |
| Macro `safe_filename` | Limpia metadatos de ruta de archivo para auditoría de lote sin exponer paths completos. |

## Gobernanza ligera

- Tests dbt (`not_null`, `unique`) en [dbt_project/models/schema.yml](dbt_project/models/schema.yml).
- **Exposure** de ejemplo apuntando al mart incremental (placeholder de dashboard).

## SLAs simulados (demo)

| Capa | Objetivo |
|------|----------|
| Reproducibilidad | `dbt build` idempotente sobre el mismo conjunto de Parquet. |
| Tiempo de build | Segundos en laptop para volúmenes de demo. |

## Seguridad

No hay datos personales en los datos sintéticos por defecto. En integración con otros proyectos, revisar columnas antes de publicar.

## Documentación relacionada

- Modelo **C4** (contexto y contenedores): [../../docs/c4-model.md](../../docs/c4-model.md).
- [README.md](README.md) — comandos Docker y bootstrap.
- [docs/adr/](docs/adr/) — ADRs del proyecto.
- Índice global: [../../docs/README.md](../../docs/README.md).
