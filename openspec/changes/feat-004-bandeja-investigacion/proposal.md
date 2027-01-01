# Change FEAT-004: Bandeja de investigación de transferencias

| Field | Value |
|-------|-------|
| Ticket | FEAT-004 |
| Tracker | none |
| Date | 2026-12-31 |
| Define loops | 2 |
| Loops since last human decision | 0 |

## Why
La lista de FEAT-002 muestra solo el ID y el estado de cada transferencia. Para saber cuál investigar
primero, el analista tiene que abrirlas una por una. La bandeja muestra en la lista los datos del trace
que orientan esa elección y permite acotarla.

## Goals
- Elegir qué transferencia investigar sin abrir cada una (OBJ-1).
- Mostrar hechos del trace, sin presentar un código de motivo como si fuera la causa (OBJ-3).

## What Changes
- El analista ve, por cada transferencia, su fecha y hora de inicio, su último evento y los códigos de
  motivo de su recorrido.
- El analista filtra la lista por estado, por código de motivo o por los dos.
- El analista ordena la lista por la fecha de inicio o por ID.
- El analista busca por ID aunque los filtros oculten esa transferencia.
- Al volver de una transferencia, el analista encuentra la lista como la dejó.
- Si los datos de la lista llegan incompletos o con otro formato, el analista ve un mensaje de error en
  lugar de una pantalla en blanco.

### Relación con el PRD

| Requisito | Origen |
|---|---|
| FR-01 | RF-02 de `PRD.md`, ampliado por la bandeja pedida para el M7: fecha y hora, último evento y código de motivo |
| FR-02, FR-03 | Pedido para el M7: filtro por estado y por código de rechazo |
| FR-04 | Pedido para el M7: ordenamiento |
| FR-05 | RF-03 de `PRD.md` y pedido para el M7: búsqueda por ID |
| FR-06 | Consecuencia de filtrar: investigar varias transferencias de una misma lista |
| FR-07 | Observación A1 de la revisión del Pull Request #7, aprobada por Carina |
| NFR-01 | RNF-02 de `PRD.md`, aplicado a la lista |
| NFR-02 | RNF-03 de `PRD.md` |

### Datos esperados

| ID | Estado | Inicio | Último evento | Códigos en el recorrido |
|---|---|---|---|---|
| OP-0001 | fallida | 05/01/2026 09:15 | rechazo en origen | AM04 |
| OP-0002 | OK | 05/01/2026 10:30 | acreditación en destino | ninguno |
| OP-0003 | fallida | 05/01/2026 11:45 | rechazo en origen | AM04 |
| OP-0004 | fallida | 05/01/2026 14:20 | reversa del débito | ninguno |
| OP-0005 | fallida | 05/01/2026 16:05 | reversa del débito | AC01 |

### Supuestos tomados por Claude, por delegación
El pedido no define estos puntos. La usuaria puede cambiarlos en su revisión del Pull Request.

- La fecha y hora de una transferencia es la de su primer evento, y se llama "Inicio".
- Una transferencia con varios códigos de motivo distintos los muestra todos, en el orden del trace.
- La lista empieza ordenada de la más reciente a la más antigua. Ante la misma fecha, decide el ID.
- Los filtros ofrecen solo los estados y códigos presentes en las transferencias cargadas.
- La búsqueda por ID sigue siendo exacta, con los mensajes que define `PRD.md`.

### Decisiones de Carina tras la review de IA
Son sus veredictos sobre los hallazgos, publicados en el Pull Request #7.

- **H1, aceptado:** "La fecha debe indicar claramente qué momento de la operación representa." → AC-06, AC-07 y AC-12.
- **H3, aceptado:** "La presentación no debe inducir a interpretar que el código de rechazo pertenece a la reversa." → AC-12.
- **H5, revisión aceptada:** comparar con la spec de FEAT-002 y corregir si hay una regresión → "Dependencies".
- **H2 y H4, postergados:** "Out of Scope".

### Decisiones de Carina tras las revisiones técnicas
Son sus veredictos del 2026-12-31 sobre las observaciones A1 a A8 del Pull Request #7.

- **A1, aceptado:** corregir la validación de la respuesta de la lista. Ante una respuesta inválida, mostrar el
  error existente en lugar de dejar la pantalla en blanco, y conservar la compatibilidad con estados
  desconocidos → FR-07.
- **A2 a A8:** no cambian esta versión. Quedan en `docs/mejoras-futuras.md`.

Los criterios pasan de 12 a 14. Se mantiene un solo ticket porque Carina pidió incorporar A1 en este y no
abrir otro.

Dos precisiones de Claude, por delegación, que Carina puede cambiar en su revisión:

- Si falla una sola transferencia, no se muestra ninguna: una lista parcial haría creer que está completa.
- Los tipos de evento y los códigos desconocidos se muestran igual que los estados desconocidos.

## Out of Scope
- Validar las respuestas de la consulta por ID y del diagnóstico. A1 se limita a la lista.
- Mostrar la zona horaria (H2). Mejora futura: hoy todos los datos usan la misma.
- Filtrar las transferencias sin código de motivo (H4). Mejora futura.
- Dashboard, indicadores y navegación lateral.
- Diagnosticar las causas "cuenta incorrecta" (AC01) y "timeout" (AB05).
- Cambiar las reglas de diagnóstico o mostrar la causa en la lista.
- Agregar o modificar operaciones simuladas.
- Buscar por una parte del ID, filtrar por fecha y paginar.
- Guardar los filtros al recargar la página.
- Modificar `PRD.md`.

## Dependencies
- FEAT-002, `openspec/changes/feat-002-consulta-web/`: la lista, la búsqueda por ID y las operaciones simuladas que esta versión amplía. Se conserva lo aprobado en su spec: lista y operación juntas desde 1100 px, y texto de 14 px o más.

## Risks and Mitigations
- El analista puede leer el código de motivo como un diagnóstico: la columna se llama "Códigos en el recorrido" y la causa solo aparece al pedir el diagnóstico.
- Una respuesta con datos faltantes puede dejar la pantalla en blanco: la aplicación la trata como un error de carga (FR-07).
- Un filtro olvidado puede hacer creer que faltan transferencias: la bandeja indica cuántas muestra del total.

## Impact
- Affected specs: bandeja-investigacion
