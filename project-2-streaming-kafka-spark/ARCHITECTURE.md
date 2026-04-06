# Arquitectura — Proyecto 2 (streaming)

## Diagrama

```mermaid
flowchart LR
  subgraph ingest [Ingesta]
    OM[Open-Meteo API]
    PR[Producer Python]
  end
  subgraph broker [Mensajeria]
    RP[Redpanda Kafka API]
  end
  subgraph process [Procesamiento]
    SS[Spark Structured Streaming]
  end
  subgraph sink [Salida]
    MN[(MinIO S3 Parquet)]
    CP[(Checkpoint volumen)]
  end
  OM --> PR --> RP --> SS
  SS --> MN
  SS --> CP
```

## Flujo de datos

1. El **productor** hace polling periódico a Open-Meteo (sin API key) y serializa eventos JSON al topic `weather_samples`.
2. **Redpanda** almacena el log de eventos con semántica **at-least-once** hacia el consumidor.
3. **Spark Structured Streaming** lee el topic, aplica **watermark** y **ventanas** de 1 minuto, agrega por ciudad y escribe **Parquet** append-only en MinIO.
4. El **checkpoint** de Spark vive en un volumen Docker para recuperación ante reinicios del job.

## Decisiones

| Decisión | Motivo |
|----------|--------|
| Redpanda en lugar de Kafka “full” | Menor consumo de RAM en laptop; API compatible con clientes Kafka. |
| Listener PLAINTEXT en puerto interno 29092 | Configuración estable en Docker sin depender de flags experimentales de versiones nuevas de Redpanda. |
| Productor por polling REST en lugar de WebSocket | Misma fuente pública sin login; más simple de depurar que un feed WS en contenedor. |
| Parquet en MinIO (S3A) | Misma familia de patrones que en el lago del Proyecto 1; portabilidad a AWS. |
| Job con tiempo acotado (`STREAM_SECONDS`) | El demo termina solo y libera recursos; en producción sería un servicio de larga duración. |

## SLAs simulados (demo)

| Aspecto | Objetivo |
|---------|----------|
| Latencia extremo a extremo | Segundos a minutos (polling + micro-batch Spark). |
| Disponibilidad del broker | Asumida mientras el contenedor Redpanda esté sano. |
| Recuperación | Reprocesar desde checkpoint o borrar checkpoint para replay controlado. |

## Operational semantics (idempotency, late data, exactly-once)

**ES (resumen):** Spark escribe Parquet **solo append** por micro-batch. De **Kafka a Spark** lo habitual es **at-least-once**; el **exactly-once** extremo a extremo exige sinks idempotentes o formatos transaccionales (p. ej. Delta/Iceberg) más diseño — no es objetivo de esta demo.

**EN (short):** Spark writes **append-only** Parquet per micro-batch. **Kafka → Spark** is typically **at-least-once**; end-to-end **exactly-once** to a sink needs transactional/idempotent sinks or table formats (e.g. Delta/Iceberg) plus design — not claimed in this demo.

### Idempotencia / Idempotency

**ES:** La salida a MinIO es **append** por disparo: si un batch se re-ejecuta tras fallo, pueden existir **filas duplicadas** o ventanas repetidas en almacenamiento. En producción se suele: **deduplicar downstream** (p. ej. por clave de evento y ventana), **compactar** particiones, o escribir en formatos con **upsert** (Delta/Iceberg) con idempotencia explícita.

**EN:** Output is **append** per trigger; retries can duplicate rows at rest. Production patterns: downstream **dedup**, **compaction**, or **upsert-capable** table formats.

### Datos tardíos / Late data

**ES:** El **watermark** (p. ej. 2 minutos en el README) define cuánto tiempo siguen abiertas las ventanas agregadas respecto al reloj de evento. Eventos con timestamp **más antiguos que el watermark** quedan fuera del agregado (se descartan para la ventana). Alternativa en entornos avanzados: **side output** de “late records” para auditoría o corrección manual.

**EN:** The **watermark** bounds how late an event can be for windowed aggregation; older events are dropped from the windowed result. **Side outputs** can capture late records for audit or backfill workflows.

### Exactly-once vs at-least-once

| Capa | Comportamiento típico (demo) |
|------|------------------------------|
| Productor → Kafka | **At-least-once** (reintentos pueden duplicar en el log). |
| Kafka → Spark | **At-least-once** por offsets; reprocesos tras fallo. |
| Spark → Parquet (MinIO) | **Append**; sin transacción multi-fichero → duplicados posibles si el batch se repite. |
| “Exactly-once” end-to-end | Requiere **sink idempotente**, **transacciones** (p. ej. Delta), o diseño explícito de **deduplicación**; no es el objetivo de este compose. |

## Seguridad

Credenciales MinIO por defecto son **solo para desarrollo local**. No usar en producción.

## Documentación relacionada

- Modelo **C4** (contexto y contenedores): [../../docs/c4-model.md](../../docs/c4-model.md).
- [README.md](README.md) — cómo ejecutar el stack.
- [docs/adr/](docs/adr/) — registros de decisiones de arquitectura (ADR).
- Índice global: [../../docs/README.md](../../docs/README.md).
