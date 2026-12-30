# ADR-003: Filtrar y ordenar la bandeja en la pantalla

| Field | Value |
|-------|-------|
| Date | 2026-12-30 |
| Ticket | FEAT-004 |
| Status | Accepted |

## Context
La bandeja filtra por estado y por código de motivo, y ordena por fecha o por ID. La API ya devolvía
todas las operaciones en un solo pedido. `PRD.md` deja la paginación fuera de alcance y prevé 30
operaciones fijas más las que genere el analista.

## Options considered

### Option 1: filtrar y ordenar en la API
- **Pros:** sirve para cualquier volumen y para otros clientes de la API.
- **Cons:** cada cambio de filtro es un pedido, con su espera, su error y sus respuestas fuera de orden; la API tendría que informar también qué opciones existen.

### Option 2: filtrar y ordenar en la pantalla
- **Pros:** la respuesta es inmediata, no suma estados de carga ni parámetros que validar, y las opciones salen de los datos recibidos.
- **Cons:** la pantalla recibe siempre todas las operaciones; con miles dejaría de ser razonable.

## Decision
Se eligió filtrar y ordenar en la pantalla, porque el volumen previsto es chico y la lista completa ya
viajaba en un pedido. La API resume cada trace (fecha, último evento y códigos), así la pantalla no
interpreta eventos.

## Consequences
- El filtro y el orden quedaron en funciones puras, en `frontend/src/bandeja.ts`.
- `GET /api/operaciones` sumó tres campos y no recibió parámetros.
- Si se incorpora la paginación, el filtro y el orden pasan a la API y esta decisión se reemplaza.
