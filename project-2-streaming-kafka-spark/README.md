# Proyecto 2 — Streaming (Redpanda + Spark Structured Streaming)

Demuestra **eventos en tiempo casi real**: un productor hace polling a **Open-Meteo** (sin API key) y publica JSON en **Redpanda** (API compatible con Kafka). Un job **Spark Structured Streaming** agrega por ventana de tiempo y escribe **Parquet** en **MinIO** (S3).

## Requisitos

- Docker Compose v2
- **~4 GB RAM** recomendados
- Puertos **19092** (Kafka desde el host), **9010/9011** (MinIO)

## Arranque

```bash
cd project-2-streaming-kafka-spark
docker compose build
docker compose up --abort-on-container-exit streaming
```

El servicio `streaming` corre un tiempo acotado (`STREAM_SECONDS`, por defecto **90s**) y termina con código 0. El productor y Redpanda siguen arriba hasta que detengas el stack con `docker compose down`.

Consola MinIO: http://localhost:9011 (`minioadmin` / `minioadmin`). Bucket: **`lake-streaming`**, prefijo **`streaming/silver/weather_windows`**.

Para más detalle (idempotencia, datos tardíos, exactly-once): [ARCHITECTURE.md](ARCHITECTURE.md#operational-semantics-idempotency-late-data-exactly-once).

## Semántica de entrega

| Componente | Comportamiento |
|------------|----------------|
| Productor → broker | **At-least-once** (reintentos `KafkaProducer`, `acks=all`). Puede haber duplicados lógicos si hay reintentos. |
| Broker → Spark | **At-least-once** por offset; el micro-batch puede reprocesar tras fallos. |
| Spark → MinIO | Salida **append** de Parquet por disparo; **checkpoint** en volumen Docker para recuperación. |
| Watermark | **2 minutos** — eventos muy tardíos se descartan del agregado. |

## Ejecución larga, backpressure y recuperación (opcional)

Por defecto el job termina a los **90s** para CI y demos cortas. Para un **servicio de larga duración** y ajustar **backpressure** (micro-batches más pequeños):

```bash
docker compose -f docker-compose.yml -f docker-compose.longrun.yml up
```

`docker-compose.longrun.yml` fija `STREAM_SECONDS=0` (el job **no** para solo por tiempo; detén con `Ctrl+C` o `docker compose stop streaming`), `MAX_OFFSETS_PER_TRIGGER`, `TRIGGER_PROCESSING_TIME` y `SPARK_SQL_SHUFFLE_PARTITIONS`. También puedes exportar estas variables en tu entorno o en `docker-compose.override.yml`.

| Variable | Rol |
|----------|-----|
| `STREAM_SECONDS` | `<=0` = esperar indefinidamente; `>0` = segundos máximos (demo/CI). |
| `MAX_OFFSETS_PER_TRIGGER` | Limita offsets por micro-batch (más bajo → menos datos por disparo, más “aire” si hay lag). |
| `TRIGGER_PROCESSING_TIME` | Cadencia del trigger Spark (p. ej. `30 seconds`). |
| `SPARK_SQL_SHUFFLE_PARTITIONS` | Particiones de shuffle del agregado en streaming. |

**Checkpoint:** el estado va al volumen `spark-p2-checkpoint`. Tras `docker compose stop streaming` y `docker compose start streaming`, el job **reanuda** desde el checkpoint. Para comparar un arranque “en frío”, borra el volumen: `docker compose down -v` (pierdes estado y salidas anteriores en MinIO según configuración).

**Fallo del productor:** `docker compose stop producer` y, tras unos minutos, `docker compose start producer` — verás un hueco en los agregados; el streaming sigue leyendo offsets del broker.

**Lag (demo):** desde el contenedor Redpanda, `rpk group list` y `rpk topic consume <topic> --num 1` para inspección rápida; métricas finas requieren Prometheus/JMX en entornos reales.

## Monitorización (demo)

- Logs del productor: frecuencia de envío y errores HTTP/Kafka.
- Logs de Spark: batches procesados (nivel WARN por defecto en Spark; sube a INFO si lo necesitas).

## Arquitectura y ADRs

- [ARCHITECTURE.md](ARCHITECTURE.md) — diagrama y decisiones.
- [docs/adr/](docs/adr/) — registros de decisiones (Redpanda, checkpoint, etc.).

## Variante sin API externa

El productor ya es tolerante a fallos de red (log + continúa). Para pruebas totalmente offline, sustituye `producer.py` por un generador sintético que escriba al mismo topic.

## Tests (host, opcional)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-producer.txt pytest
pytest -q
```

También se valida que `streaming_job/stream_to_minio.py` compile (sin ejecutar Spark en pytest).
