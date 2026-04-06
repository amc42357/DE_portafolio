# ADR 0002 — Checkpoint de Spark en volumen Docker

## Estado

Aceptado

## Contexto

Structured Streaming requiere un directorio de checkpoint para metadatos de progreso y recuperación ante fallos.

## Decisión

Montar un **volumen nombrado** en `/checkpoint/streaming` en lugar de MinIO para el checkpoint, reduciendo dependencia circular y latencia en el demo.

## Consecuencias

- Borrar el volumen implica replay desde offsets según política Kafka (`startingOffsets`); documentado en el runbook.
