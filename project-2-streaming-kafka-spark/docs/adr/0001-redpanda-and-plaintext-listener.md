# ADR 0001 — Redpanda y listener PLAINTEXT en 29092

## Estado

Aceptado

## Contexto

Se necesita un broker compatible con Kafka para Spark Structured Streaming sin operar un clúster ZooKeeper/Kafka completo en laptops con poca RAM.

## Decisión

Usar la imagen oficial de **Redpanda** con arranque simplificado (v23.x) y dos listeners: **PLAINTEXT** en `redpanda:29092` para tráfico entre contenedores y **OUTSIDE** en 9092 mapeado al host para herramientas externas opcionales.

## Consecuencias

- TLS no habilitado: aceptable solo en local; en producción habría que añadir SASL/TLS y políticas de red.
