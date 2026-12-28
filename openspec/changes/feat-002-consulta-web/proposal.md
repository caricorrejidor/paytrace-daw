# Change FEAT-002: Consultar y diagnosticar transferencias simuladas desde la web

| Field | Value |
|-------|-------|
| Ticket | FEAT-002 |
| Tracker | none |
| Date | 2026-12-28 |
| Define loops | 0 |
| Loops since last human decision | 0 |

## Why
FEAT-001 dejó listo el diagnóstico AM04, pero el analista de pagos no tiene forma de usarlo:
no hay pantalla ni operaciones para consultar. Esta es la primera versión visual de PayTrace:
el analista consulta una transferencia simulada, ve su trace y pide su diagnóstico con la
evidencia que lo prueba.

## Goals
- Investigar una transferencia desde un solo lugar, sin seguir su ID log por log (OBJ-1).
- Mostrar cada diagnóstico junto con el evento del trace que lo respalda (OBJ-2).
- No mostrar una causa cuando la operación no tiene fallo o el caso no está cubierto (OBJ-3).

## What Changes
- El analista ve una lista de transferencias simuladas con su estado y puede elegir una.
- El analista busca una transferencia por su ID y recibe un aviso claro si no existe o está mal escrito.
- El analista ve el trace en orden cronológico, con la hora y el emisor de cada evento.
- El analista pide el diagnóstico y ve la causa, los eventos citados, la recomendación y su evidencia.
- El analista inicia la aplicación en su equipo con un solo comando, siguiendo el README.

### Relación con el PRD

| Requisito | Origen en `PRD.md` |
|---|---|
| FR-01 | RF-02; AC-02, con estados OK y fallida |
| FR-02 | RF-03; AC-03, AC-04 y AC-11 |
| FR-03 | RF-04; AC-05, con los datos de evento definidos en Términos |
| FR-04 | RF-05 a RF-08, con el alcance de FEAT-001; pasos 4 y 5 del flujo principal |
| FR-05 | RF-09; AC-10 |
| FR-06 | Límite temporal de esta versión, heredado de FEAT-001 |
| NFR-01 | Pedido de la usuaria del 2026-12-28 |
| NFR-02 | RNF-01 y RNF-02, sobre las operaciones de este ticket |
| NFR-03 | RNF-03 |

### Operaciones simuladas de esta versión

| ID | Estado | Trace | Qué muestra al pedir el diagnóstico |
|---|---|---|---|
| OP-0001 | Fallida | Orden enviada → rechazo en origen AM04 | "fondos insuficientes" |
| OP-0002 | OK | Orden enviada → débito en origen → aceptación del proveedor → acreditación en destino | Aviso de que no hay fallo |
| OP-0003 | Fallida | Orden enviada → débito en origen → rechazo en origen AM04 | "no concluyente", evidencia contradictoria |
| OP-0004 | Fallida | Orden enviada → débito en origen → reversa del débito | "no concluyente", sin evento clave |
| OP-0005 | Fallida | Orden enviada → débito en origen → rechazo del banco destino AC01 → reversa del débito | Aviso de caso no cubierto |

### Decisiones aprobadas por la usuaria el 2026-12-28
- Cada evento muestra su hora y su emisor.
- Una operación OK muestra el mensaje del PRD, en lugar del aviso de caso no cubierto.
- La interfaz es profesional, sencilla y de estética fintech. No se expresa como criterio medible: la usuaria la aprueba viendo la pantalla antes de cerrar el desarrollo.

## Out of Scope
- Generar operaciones desde la pantalla (RF-01).
- Diagnosticar las causas "cuenta incorrecta" (AC01) y "timeout" (AB05).
- Operaciones pendientes y plazo de espera (RF-10).
- El conjunto de evaluación de 25 operaciones y los archivos de prueba del PRD.
- Cambiar las reglas de diagnóstico de FEAT-001.
- Guardar, modificar o borrar operaciones; bases de datos.
- Login, roles y permisos.
- Publicar la aplicación en un servidor, contenedores y CI.
- Modificar `PRD.md`.

## Dependencies
- FEAT-001, `openspec/changes/feat-001-diagnostico-am04/`: el diagnóstico que esta versión muestra, con sus causas, textos y reglas.
- `PRD.md`: definiciones de operación, evento, emisor y trace, formato del ID y textos de los mensajes.
- Ningún servicio externo.

## Risks and Mitigations
- La pantalla repite las reglas y llega a contradecir al diagnóstico: FR-04 exige mostrar exactamente lo que devuelve FEAT-001.
- Los datos nuevos de cada evento alteran el diagnóstico: los criterios de FEAT-001 se siguen verificando sin cambios de resultado.
- El analista confunde "caso no cubierto" con "no concluyente": FR-06 lo muestra como un aviso, sin causa ni recomendación.

## Impact
- Affected specs: consulta (nueva)
