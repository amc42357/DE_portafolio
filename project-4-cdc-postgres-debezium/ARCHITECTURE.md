# Arquitectura — CDC Postgres → Debezium → Redpanda

## Diagrama

```mermaid
flowchart LR
  subgraph oltp [OLTP]
    PG[(PostgreSQL_15)]
  end
  subgraph connect [Kafka_Connect]
    KC[Debezium_PostgresConnector]
  end
  subgraph broker [Broker]
    RP[Redpanda_Kafka_API]
  end
  subgraph clients [Clients]
    RPK[rpk_or_Python_consumer]
  end
  PG -->|WAL_logical_decoding| KC
  KC -->|produce_JSON| RP
  RP --> RPK
```

## Flujo de datos

1. **Transacciones** en tablas `customers` y `orders` se escriben en Postgres.
2. El conector lee el **WAL** (`pgoutput`), opcionalmente hace **snapshot inicial** de las tablas incluidas y emite eventos al broker.
3. Los topics siguen el prefijo `topic.prefix` (`cdc_demo`) + esquema + tabla, p. ej. `cdc_demo.public.orders`.
4. El payload es el **envelope** Debezium (`before`, `after`, `op`, `source`, …).

## Semántica de entrega

| Tramo | Comportamiento típico |
|-------|------------------------|
| Postgres → Connect | **Al menos una vez** a nivel de registro lógico; reinicios pueden repetir lectura de LSN hasta confirmación. |
| Connect → Kafka | **Al menos una vez**; depende de `acks` y reintentos del productor de Connect. |
| Kafka → consumidor | **Al menos una vez** salvo que el consumidor gestione idempotencia y offsets de forma estricta. |

**Orden:** con una partición por clave primaria (tabla con PK), Debezium suele enviar por partición de Kafka coherente con la clave; no garantiza orden global entre tablas.

## Qué no demuestra este repo

- **Exactly-once end-to-end** hacia un data lake o DWH (haría falta transacciones en sink, deduplicación, etc.).
- **Esquema evolutivo** completo (compatibilidad hacia atrás/adelante en todos los consumidores).
- **Alta disponibilidad** de Connect o del broker (un solo nodo de cada uno).
- **Seguridad** (TLS, SASL, secretos rotados) — todo en claro para local.

## Operación

- **Estado del conector:** `GET http://localhost:8083/connectors/cdc-demo-connector/status`
- **Topics internos de Connect:** `connect_configs`, `connect_offsets`, `connect_status` en Redpanda.
- Tras **borrar el volumen** de Postgres, hay que volver a registrar el conector (`docker compose up` ejecuta `connect-setup` de nuevo).

## Enlaces

- ADRs: [docs/adr/](docs/adr/)
- Índice monorepo: [../../docs/README.md](../../docs/README.md)
