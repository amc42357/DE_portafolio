# Architecture Decision Records (ADR)

Esta carpeta (`docs/adr`) concentra **decisiones de arquitectura** del portafolio completo. Cada ADR sigue un formato breve: contexto, decisión, consecuencias.

## Índice

| ADR | Título |
|-----|--------|
| [0001-use-local-object-storage-for-lake.md](0001-use-local-object-storage-for-lake.md) | Almacenamiento objeto local (MinIO) para capas lago |
| [0002-separate-compose-per-project.md](0002-separate-compose-per-project.md) | Un `docker-compose` por proyecto |
| [0003-parquet-now-delta-iceberg-later.md](0003-parquet-now-delta-iceberg-later.md) | Parquet como formato actual; Delta/Iceberg como evolución |

## Qué documenta habitualmente un Data Engineer

Además de diagramas y ADRs, en equipos reales se suelen entregar (adaptado al alcance):

| Entregable | Descripción breve |
|------------|-------------------|
| **Arquitectura de datos** | Diagramas de contexto, contenedores y flujo (batch/stream); este repo: `ARCHITECTURE.md` por proyecto. |
| **ADRs** | Decisiones difíciles de revertir (herramientas, patrones de ingestión, formato de almacenamiento). |
| **Contratos de datos** | Esquema, claves, nullability, SLAs de frescura; en dbt: `schema.yml`, tests; en batch: expectativas GE o equivalente. |
| **Diccionario / glosario** | Definición de métricas y entidades de negocio; ver [../data-dictionary.md](../data-dictionary.md). |
| **Runbook operativo** | Cómo levantar, ejecutar, reintentar y verificar; ver [../runbooks/portfolio-runbook.md](../runbooks/portfolio-runbook.md). |
| **Calidad y observabilidad** | Qué se valida, dónde falla el pipeline, logs clave; enlazado en cada README de proyecto. |
| **Seguridad y cumplimiento** | Clasificación de datos, secretos, PII; sección en cada `ARCHITECTURE.md` y [../security-and-compliance.md](../security-and-compliance.md). |

## Convención de nombres

- `NNNN-titulo-corto-en-minusculas.md` con número secuencial de 4 dígitos.
