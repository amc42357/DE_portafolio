# ADR 0001 — Debezium + PostgreSQL + Redpanda para CDC local

## Estado

Aceptada

## Contexto

El portafolio necesitaba mostrar **cambios de fila** desde un sistema **OLTP** sin depender solo de APIs públicas. Opciones habituales:

- **Debezium** (Kafka Connect) leyendo WAL con plugin lógico.
- **Outbox pattern** (tabla de eventos + proceso publicador).
- **Triggers** y escritura manual a Kafka.

## Decisión

Usar **Debezium PostgreSQL connector** con plugin **`pgoutput`**, **Kafka Connect** en la imagen oficial `quay.io/debezium/connect`, y **Redpanda** como broker compatible con la API de Kafka **sin ZooKeeper**, alineado con el Proyecto 2.

## Consecuencias

- **Pros:** Contrato de eventos estándar (envelope Debezium), reutilización de herramientas (Kafka Connect REST, `rpk`), camino claro hacia MSK en cloud.
- **Contras:** Más RAM y contenedores que un script mínimo; Connect y snapshot inicial pueden tardar **tens de segundos** en máquinas lentas.
- **Demo:** credenciales del conector apuntan al usuario `app` (superusuario del contenedor) para evitar fricción con permisos de **publicación**; en producción se usaría un usuario con **mínimo privilegio** y políticas de seguridad definidas.

## Alternativas descartadas (por ahora)

- **Outbox:** más control de esquema y menos acoplamiento al WAL, pero añade lógica de aplicación y jobs de publicación no necesarios para un POC de CDC físico.
- **Kafka Apache completo con ZooKeeper:** más peso operativo para el mismo objetivo educativo.
