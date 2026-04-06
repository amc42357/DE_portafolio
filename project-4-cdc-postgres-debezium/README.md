# Proyecto 4 — OLTP + CDC (PostgreSQL + Debezium + Redpanda)

Demuestra **cambios de fila** desde una base **transaccional** hacia un broker **compatible con Kafka** usando **Debezium** (logical decoding `pgoutput`). Pensado para portafolio local; en producción se sustituye Postgres por RDS/Aurora y el broker por MSK u otro Kafka gestionado.

## Requisitos

- Docker Compose v2
- **~4–6 GB RAM** Docker (Redpanda + Connect + Postgres)
- Puertos en el host (evitan solaparse con el Proyecto 2):
  - **5434** → Postgres
  - **39092** → API Kafka (Redpanda `OUTSIDE`)
  - **8083** → Kafka Connect REST (registro del conector)

## Arranque

```bash
cd project-4-cdc-postgres-debezium
docker compose up -d
```

Esto levanta **Redpanda**, **Postgres** (`wal_level=logical`), **Kafka Connect** (imagen Debezium) y un contenedor **one-shot** `connect-setup` que registra el conector `cdc-demo-connector`.

Comprueba el conector:

```bash
curl -s http://localhost:8083/connectors/cdc-demo-connector/status | jq .
```

## Ver mensajes CDC

**Opción A — `rpk` (dentro de Redpanda):**

```bash
docker compose exec redpanda rpk topic list
docker compose exec redpanda rpk topic consume cdc_demo.public.orders --num 5 --offset start
```

**Opción B — consumidor Python (perfil `demo`):**

```bash
docker compose --profile demo run --rm consumer
```

Usa `KAFKA_BOOTSTRAP=redpanda:29092` dentro de la red Docker. Desde el host, para el mismo script con venv local:

```bash
pip install -r consumer/requirements.txt
python consumer/print_consumer.py --bootstrap 127.0.0.1:39092 --max-messages 10
```

## Generar más eventos (mutaciones OLTP)

Con el stack arriba:

```bash
pip install -r scripts/requirements-seed.txt
python scripts/seed_mutations.py
```

Por defecto conecta a `postgresql://app:appsecret@127.0.0.1:5434/cdc_demo`. Vuelve a consumir topics para ver `c`/`u`/`d` en el payload Debezium.

## Credenciales (solo demo)

- Postgres: usuario **`app`** / **`appsecret`** (superusuario del contenedor oficial — **no** uses este patrón en producción; allí un rol con **mínimo privilegio** y slot de replicación dedicado).
- Conector Debezium usa las mismas credenciales en `scripts/connector.json` solo para simplificar permisos de **publicación** y snapshot inicial.

## Reset limpio

Si cambias el conector o el slot de replicación, puede fallar al re-registrar. Borra volúmenes:

```bash
docker compose down -v
docker compose up -d
```

## Tests (host, opcional)

Sin levantar Docker, pytest valida: JSON del conector Debezium, SQL de init, script `register_connector.sh`, compilación de `seed_mutations.py` y `print_consumer.py`, y (si tienes `docker` en el PATH) `docker compose config`.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -q
```

Misma idea que P1/P2: comprobaciones estáticas; el **smoke** del stack CDC está en CI manual ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) → `workflow_dispatch` → job `cdc-stack-smoke`).

## Documentación

- [ARCHITECTURE.md](ARCHITECTURE.md) — flujo, semántica de entrega, límites del demo
- [docs/adr/](docs/adr/) — decisiones (Debezium vs outbox, Redpanda local, etc.)
- Índice global del monorepo: [../../docs/README.md](../../docs/README.md)
