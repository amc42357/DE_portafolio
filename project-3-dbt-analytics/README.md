# Proyecto 3 — Analytics engineering (dbt + DuckDB)

Proyecto **liviano**: modelado en capas, **incremental**, **tests**, **macros**, **exposures** y datos generados localmente (sin APIs). Puedes reutilizar Parquet del Proyecto 1 copiándolo a `data/raw/` si lo deseas; el flujo por defecto usa el script de semillas.

## Arquitectura y ADRs

- [ARCHITECTURE.md](ARCHITECTURE.md) — diagrama y decisiones.
- [docs/adr/](docs/adr/) — ADRs (DuckDB, incremental, etc.).

## Tests (host)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install numpy pandas pyarrow pytest
pytest
```

## Requisitos

- Docker Compose v2 **o** Python 3.11+ local con `dbt-duckdb` y `pandas`.

## Datos

```bash
cd project-3-dbt-analytics
python scripts/bootstrap_data.py --mode initial
# Opcional: segunda carga incremental de demo
python scripts/bootstrap_data.py --mode append
```

## Perfiles dbt: `dev` (Docker) vs `ci` (host / GitHub Actions)

| Target | Uso | DuckDB | Parquet raw |
|--------|-----|--------|---------------|
| **`dev`** | `docker compose run …` (ruta de contenedor `/work`) | `/work/data/analytics.duckdb` | Por defecto `/work/data/raw/*.parquet` vía `env_var` en [dbt_project/models/staging/stg_api_events.sql](dbt_project/models/staging/stg_api_events.sql) |
| **`ci`** | Sin Docker: laptop o CI | `../data/analytics.duckdb` relativo al `profiles.yml` | Variable **`DBT_RAW_PARQUET_GLOB`** (obligatoria fuera de Docker), p. ej. `../data/raw/*.parquet` |

Ejemplo local (sin Docker), desde la carpeta `dbt_project/`:

```bash
cd dbt_project
export DBT_RAW_PARQUET_GLOB="../data/raw/*.parquet"
dbt build --profiles-dir . --target ci
```

## dbt con Docker

```bash
docker compose build
docker compose run --rm dbt dbt build --project-dir /work/dbt_project --profiles-dir /work/dbt_project
```

Con Docker no hace falta definir `DBT_RAW_PARQUET_GLOB` (valor por defecto `/work/data/raw/*.parquet`).

Tras `--mode append`, vuelve a ejecutar:

```bash
docker compose run --rm dbt dbt run --select fct_api_events_incremental --project-dir /work/dbt_project --profiles-dir /work/dbt_project
docker compose run --rm dbt dbt test --project-dir /work/dbt_project --profiles-dir /work/dbt_project
```

La base DuckDB queda en `data/analytics.duckdb` en el host (volumen montado).

## Documentación dbt

```bash
docker compose run --rm dbt dbt docs generate --project-dir /work/dbt_project --profiles-dir /work/dbt_project
docker compose run --rm -p 8088:8080 dbt dbt docs serve --project-dir /work/dbt_project --profiles-dir /work/dbt_project --host 0.0.0.0 --port 8080
```

Abre http://localhost:8088 en el host mapeando el puerto si hace falta (`-p 8088:8080`), para no chocar con Airflow del P1 en 8080.

## Integración con Proyecto 1

Exporta Parquet de silver (por ejemplo `breweries`) al directorio `data/raw/` y ajusta `stg_api_events.sql` para alinear nombres de columnas, o crea un nuevo modelo `stg_` dedicado.
