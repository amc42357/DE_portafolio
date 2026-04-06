# Spark: escala local y tuning (P1) / Spark scale and tuning (P1)

**ES:** Guía corta para **ajustar PySpark** en el portafolio sin confundir un portátil con un **cluster YARN/Kubernetes**. Los valores por defecto del DAG siguen siendo seguros para CI y demos rápidas.

**EN:** Short guide for tuning **PySpark** in this portfolio without treating a laptop as a **YARN/Kubernetes cluster**. DAG defaults remain safe for CI and quick demos.

---

## Variables de entorno (Proyecto 1)

Definidas en [`project-1-lakehouse-batch/jobs/silver_transform.py`](../project-1-lakehouse-batch/jobs/silver_transform.py) y leídas por el proceso Spark del worker de Airflow:

| Variable | Por defecto | Notas |
|----------|-------------|--------|
| `SPARK_SQL_SHUFFLE_PARTITIONS` | `4` | Subir si hay **shuffles** grandes en `local[*]`; en cluster suele ser varios cientos/miles según datos. |
| `SPARK_SQL_ADAPTIVE_ENABLED` | `true` | AQE (Spark 3.x): reordena joins/shuffles en runtime. |
| `SPARK_SQL_ADAPTIVE_COALESCE_PARTITIONS_ENABLED` | `true` | Reduce particiones de salida cuando AQE lo estima útil. |

**ES:** En Airflow puedes fijarlas en el `Dockerfile`, en `docker-compose.yml` bajo el servicio común, o en el operador que lanza el job si exportas el entorno antes de `spark-submit`.

**EN:** In Airflow, set them via the common Docker image/env, or export them in the operator that launches the Spark job.

---

## Parámetros frecuentes (referencia)

| Parámetro Spark | Cuándo tocarlo |
|-----------------|----------------|
| `spark.sql.shuffle.partitions` | Tras un join/agrupación amplia; demasiado alto en local puede **ralentizar** por overhead. |
| `spark.sql.adaptive.*` | Datos **skew** o tamaños de partición desiguales; en producción casi siempre activados. |
| `maxRecordsPerFile` (DataFrameWriter) | Controlar **tamaño de fichero** Parquet en el lake (no está aplicado en el job demo actual; útil al escribir silver masivo). |
| Particiones **Kafka** vs **shuffle Spark** | Más particiones en topic **aumentan paralelismo de lectura**; el shuffle de Spark es independiente — hay que dimensionar ambos. |

---

## Datos más grandes que las APIs

Para ensayar **particionamiento** y tiempos sin depender de APIs públicas, usa el script opcional [`project-1-lakehouse-batch/scripts/generate_synthetic_bronze.py`](../project-1-lakehouse-batch/scripts/generate_synthetic_bronze.py) (Parquet local particionado). **No** forma parte del DAG por defecto y **no** se ejecuta en CI.

---

## Límites honestos

**ES:** Un `local[*]` con 8 GB de RAM **no** sustituye pruebas de carga en **EMR**, **Dataproc** o **Glue** con métricas de producto (Spark UI, ganglia, executor OOMs, spill). Usa este repo para **patrones y criterio**, no para benchmarks publicables.

**EN:** `local[*]` on 8 GB RAM does **not** replace load tests on **EMR**, **Dataproc**, or **Glue** with production metrics (Spark UI, executor OOMs, spill). Use this repo for **patterns and judgment**, not for publishable benchmarks.
