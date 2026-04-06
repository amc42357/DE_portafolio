# Proyecto 1 — Lakehouse batch (local)

Pipeline **bronze → silver → calidad → gold** con APIs públicas (sin login), **MinIO** (S3), **Apache Airflow**, **PySpark**, **Great Expectations** y **dbt + DuckDB**.

## Requisitos

- Docker Compose v2
- **~6–8 GB RAM** para Airflow + Spark + Postgres + MinIO
- Puerto **8080** (Airflow UI), **9000/9001** (MinIO API/consola)

## Arranque

```bash
cd project-1-lakehouse-batch
# Opcional (permisos en volúmenes Linux/macOS):
# export AIRFLOW_UID=$(id -u)
docker compose build
docker compose up -d
```

Espera a que el scheduler esté sano (~1–2 min la primera vez). Abre la UI:

- **Airflow:** http://localhost:8080 — usuario `admin`, contraseña `admin`
- **MinIO:** http://localhost:9001 — `minioadmin` / `minioadmin`

## Ejecutar el DAG

1. En la UI, activa el DAG `lakehouse_batch_v1` si estuviera pausado.
2. **Trigger DAG** con la fecha lógica por defecto (o elige una).

El DAG:

1. Crea el bucket `lake` en MinIO.
2. Ingiere **Open-Meteo**, **REST Countries** y **Open Brewery DB** a bronze particionado por `dt`.
3. Ejecuta **PySpark** (modo local) para escribir silver en Parquet sobre MinIO.
4. Sincroniza silver a `./data/silver_mirror/` para consumo DuckDB.
5. Ejecuta validaciones con **Great Expectations** (`PandasDataset`).
6. Corre **dbt run** y **dbt test** hacia `/opt/airflow/data/mart.duckdb`.

## Consultar el mart localmente

Con DuckDB CLI o Python, monta el archivo generado en el volumen:

```bash
docker compose exec airflow-scheduler duckdb /opt/airflow/data/mart.duckdb -c "SELECT COUNT(*) FROM main.mart_breweries_enriched;"
```

(Si `duckdb` CLI no está en la imagen, usa `python -c "import duckdb; print(duckdb.sql(...))"` instalando duckdb en el contenedor o copia el archivo a host desde `./data/mart.duckdb`.)

## Tests (host)

Requiere **Python 3.12+** (o 3.11) para dependencias con wheels; sin `MINIO_ENDPOINT` en el entorno para que `moto` intercepte S3.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

Incluye comprobaciones de **sintaxis** de `dags/` y `jobs/silver_transform.py` sin levantar Airflow ni Spark.

## Idempotencia

- Bronze y silver usan la partición **`dt`** (fecha lógica de Airflow). Re-ejecutar el mismo `ds` **sobrescribe** las rutas silver para ese día.
- Las descargas API son idempotentes por corrida: mismo `ds` → mismas claves de objeto para esa ventana.

## Documentación adicional

- [ARCHITECTURE.md](ARCHITECTURE.md) — diagrama y decisiones.
- [docs/adr/](docs/adr/) — ADRs del proyecto.
- Spark **escala y tuning** (variables `SPARK_SQL_*` en el job silver): [../../docs/spark-scale-and-tuning.md](../../docs/spark-scale-and-tuning.md).
- **Datos sintéticos** (manual, no en el DAG por defecto): [scripts/generate_synthetic_bronze.py](scripts/generate_synthetic_bronze.py) — requiere `pip install -e ".[dev]"` (numpy/pyarrow).
- Índice global del monorepo: [../../docs/README.md](../../docs/README.md).
