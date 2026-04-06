# Runbook — Portafolio data (local)

## Antes de empezar

- Docker Desktop con suficiente RAM (ver README raíz).
- Puertos libres: **8080** (Airflow P1), **9000/9001** (MinIO P1), **19092** (Kafka P2 host), **9010/9011** (MinIO P2).

## Proyecto 1 — Lakehouse batch

### Arranque

```bash
cd project-1-lakehouse-batch
docker compose up -d
```

### Verificación

1. UI Airflow `http://localhost:8080` — usuario `admin`, contraseña `admin`.
2. DAG `lakehouse_batch_v1` en verde tras trigger manual.
3. MinIO consola `http://localhost:9001` — bucket `lake` con prefijos `bronze/` y `silver/`.
4. Archivo `data/mart.duckdb` en el host (volumen `./data`).

### Fallos frecuentes

| Síntoma | Acción |
|---------|--------|
| Spark descarga JARs lento | Primera corrida puede tardar; revisar logs del task `silver_pyspark`. |
| Permisos en `./data` | Ajustar `AIRFLOW_UID` al usuario host (ver README del proyecto). |
| API externa falla | Reintentar DAG; revisar rate limits en logs de bronze. |

### Apagado

```bash
docker compose down
```

## Proyecto 2 — Streaming

### Ejecución acotada

```bash
cd project-2-streaming-kafka-spark
docker compose up --abort-on-container-exit streaming
```

### Verificación

- Contenedor `streaming` termina con código 0.
- MinIO P2: bucket `lake-streaming`, prefijo `streaming/silver/weather_windows/`.

### Replay desde cero

```bash
docker compose down -v
docker compose up --abort-on-container-exit streaming
```

## Proyecto 3 — Analytics

### Pipeline

```bash
cd project-3-dbt-analytics
docker compose run --rm dbt python /work/scripts/bootstrap_data.py --mode initial
docker compose run --rm dbt dbt build --project-dir /work/dbt_project --profiles-dir /work/dbt_project
```

### Carga incremental de demo

```bash
docker compose run --rm dbt python /work/scripts/bootstrap_data.py --mode append
docker compose run --rm dbt dbt run --select fct_api_events_incremental --project-dir /work/dbt_project --profiles-dir /work/dbt_project
```

## Escalación

Para este repositorio no hay on-call. En un equipo real: enlace a PagerDuty / canal Slack y dueño del dataset en el catálogo.
