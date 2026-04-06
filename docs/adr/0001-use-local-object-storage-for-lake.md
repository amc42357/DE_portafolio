# ADR 0001 — Uso de almacenamiento objeto local (MinIO) para el lago

## Estado

Aceptado

## Contexto

El portafolio debe ejecutarse sin coste de nube y ser clonable en cualquier máquina con Docker. Las capas bronze/silver y la salida streaming necesitan un almacén compatible con el protocolo S3 para reutilizar patrones de Spark (S3A) y herramientas estándar.

## Decisión

Usar **MinIO** como backend S3-compatible en contenedor, con credenciales de desarrollo documentadas explícitamente como no productivas.

## Consecuencias

- **Positivas:** Misma semántica que S3 en AWS; fácil migración a credenciales IAM y bucket real más adelante.
- **Negativas:** Operación y copias de seguridad son responsabilidad local; no hay multi-AZ ni políticas IAM finas sin capa adicional.
