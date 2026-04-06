# ADR 0002 — Un docker-compose por proyecto

## Estado

Aceptado

## Contexto

Tres proyectos compiten por RAM (Airflow + Spark + Redpanda + bases). Un único compose monolítico dificulta a un revisor levantar solo lo necesario y aumenta el riesgo de conflictos de puertos y versiones.

## Decisión

Mantener **stacks independientes** bajo `project-1-lakehouse-batch/`, `project-2-streaming-kafka-spark/` y `project-3-dbt-analytics/`, cada uno con su propio `docker-compose.yml` y documentación.

## Consecuencias

- **Positivas:** Demos acotadas, puertos documentados por proyecto, menor curva para “solo quiero ver dbt”.
- **Negativas:** Posible duplicación de imágenes base; el clonador debe leer el README raíz para el orden sugerido.
