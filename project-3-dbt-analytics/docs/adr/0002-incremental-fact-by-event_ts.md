# ADR 0002 — Tabla de hechos incremental filtrada por `event_ts`

## Estado

Aceptado

## Contexto

Hay que mostrar cargas incrementales cuando llegan nuevos archivos Parquet sin reprocesar todo el historial en cada `dbt run`.

## Decisión

Materializar `fct_api_events_incremental` como **incremental** con `unique_key='event_id'` y, en modo incremental, fila `where event_ts > (select max(event_ts) from {{ this }})`.

## Consecuencias

- Asume que los nuevos eventos tienen `event_ts` estrictamente mayores que el máximo existente; violaciones requerirían estrategia merge o full-refresh.
