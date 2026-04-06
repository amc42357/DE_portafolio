# Seguridad y cumplimiento — Portafolio (ámbito demo)

Este documento describe el **postura mínima** esperada en un entorno de desarrollo local. **No sustituye** una evaluación de seguridad ni un DPIA en producción.

## Secretos

| Ubicación | Contenido | Riesgo en demo |
|-----------|-----------|----------------|
| `docker-compose.yml` / README | Usuario y contraseña MinIO, Airflow | Bajo (solo local); **rotar** si se expone la máquina a red no confiable. |
| Variables de entorno | `MINIO_*`, `LAKE_BUCKET` | No contienen claves de API de terceros (APIs públicas sin login). |

**Recomendación:** En un fork para entrevistas, usar `.env` (no versionado) y valores distintos a los por defecto.

## Datos personales (PII)

- APIs públicas usadas pueden incluir nombres de negocios y ubicaciones aproximadas (cervecerías). Tratar como **datos no sensibles de demo**; no usar para cargas reales sin revisión legal.
- Proyecto 3 genera datos **sintéticos** sin PII.

## Red y superficie de ataque

- Los servicios publican puertos en `localhost` por conveniencia. No enlazar `0.0.0.0` a redes públicas sin firewall y TLS.
- MinIO y Airflow no están endurecidos para Internet.

## Cumplimiento (GDPR / normativa local)

No aplica a datos sintéticos locales. Si se conectaran fuentes reales, documentar base legal, retención y derechos de los interesados en el catálogo de datos.

## Auditoría

- Los ADRs en `docs/adr/` y los DAGs definen el comportamiento esperado.
- En producción: auditoría de acceso a buckets, logs de Airflow persistentes y trazabilidad dbt (artifacts en CI).
