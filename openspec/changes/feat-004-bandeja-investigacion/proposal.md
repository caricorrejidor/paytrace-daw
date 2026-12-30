# Change FEAT-004: Bandeja de investigación de transferencias

| Field | Value |
|-------|-------|
| Ticket | FEAT-004 |
| Tracker | none |
| Date | 2026-12-30 |
| Define loops | 0 |
| Loops since last human decision | 0 |

## Why
La lista de FEAT-002 muestra solo el ID y el estado de cada transferencia. Para saber cuál investigar
primero, el analista tiene que abrirlas una por una. La bandeja muestra en la lista los datos del trace
que orientan esa elección y permite acotarla.

## Goals
- Elegir qué transferencia investigar sin abrir cada una (OBJ-1).
- Mostrar hechos del trace, sin presentar un código de motivo como si fuera la causa (OBJ-3).

## What Changes
- El analista ve, por cada transferencia, su fecha y hora, su último evento y sus códigos de motivo.
- El analista filtra la lista por estado, por código de motivo o por los dos.
- El analista ordena la lista por fecha o por ID.
- El analista busca por ID aunque los filtros oculten esa transferencia.
- Al volver de una transferencia, el analista encuentra la lista como la dejó.

### Relación con el PRD

| Requisito | Origen |
|---|---|
| FR-01 | RF-02 de `PRD.md`, ampliado por la bandeja pedida para el M7: fecha y hora, último evento y código de motivo |
| FR-02, FR-03 | Pedido para el M7: filtro por estado y por código de rechazo |
| FR-04 | Pedido para el M7: ordenamiento |
| FR-05 | RF-03 de `PRD.md` y pedido para el M7: búsqueda por ID |
| FR-06 | Consecuencia de filtrar: investigar varias transferencias de una misma lista |
| NFR-01 | RNF-02 de `PRD.md`, aplicado a la lista |
| NFR-02 | RNF-03 de `PRD.md` |

### Datos esperados

| ID | Estado | Fecha y hora | Último evento | Códigos de motivo |
|---|---|---|---|---|
| OP-0001 | fallida | 05/01/2026 09:15 | rechazo en origen | AM04 |
| OP-0002 | OK | 05/01/2026 10:30 | acreditación en destino | ninguno |
| OP-0003 | fallida | 05/01/2026 11:45 | rechazo en origen | AM04 |
| OP-0004 | fallida | 05/01/2026 14:20 | reversa del débito | ninguno |
| OP-0005 | fallida | 05/01/2026 16:05 | reversa del débito | AC01 |

### Supuestos tomados por Claude, por delegación
El pedido no define estos puntos. La usuaria puede cambiarlos en su revisión del Pull Request.

- La fecha y hora de una transferencia es la de su primer evento.
- Una transferencia con varios códigos de motivo distintos los muestra todos, en el orden del trace.
- La lista empieza ordenada de la más reciente a la más antigua. Ante la misma fecha, decide el ID.
- Los filtros ofrecen solo los estados y códigos presentes en las transferencias cargadas.
- La búsqueda por ID sigue siendo exacta, con los mensajes que define `PRD.md`.

## Out of Scope
- Dashboard, indicadores y navegación lateral.
- Diagnosticar las causas "cuenta incorrecta" (AC01) y "timeout" (AB05).
- Cambiar las reglas de diagnóstico o mostrar la causa en la lista.
- Agregar o modificar operaciones simuladas.
- Buscar por una parte del ID, filtrar por fecha y paginar.
- Guardar los filtros al recargar la página.
- Modificar `PRD.md`.

## Dependencies
- FEAT-002, `openspec/changes/feat-002-consulta-web/`: la lista, la búsqueda por ID y las operaciones simuladas que esta versión amplía.

## Risks and Mitigations
- El analista puede leer el código de motivo como un diagnóstico: la columna se llama "Código de motivo" y la causa solo aparece al pedir el diagnóstico.
- Un filtro olvidado puede hacer creer que faltan transferencias: la bandeja indica cuántas muestra del total.

## Impact
- Affected specs: bandeja-investigacion
