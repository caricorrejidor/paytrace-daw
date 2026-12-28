# Change FEAT-001: Diagnosticar transferencia rechazada por fondos insuficientes (AM04)

| Field | Value |
|-------|-------|
| Ticket | FEAT-001 |
| Tracker | none |
| Date | 2026-12-28 |
| Define loops | 1 |
| Loops since last human decision | 0 |

## Why
Hoy el analista de pagos sigue el ID de una transferencia rechazada por varios logs, y el
diagnóstico no siempre cita qué evento lo prueba. Esta es la primera funcionalidad de PayTrace:
diagnosticar el rechazo por fondos insuficientes (AM04) a partir del trace, con su evidencia.

Principio del `PRD.md`: PayTrace nunca nombra una causa sin citar el evento que la prueba.

## Goals
- Dar siempre la causa "fondos insuficientes" cuando el trace la prueba, con el evento que la respalda (OBJ-2 y OBJ-4, parte AM04).
- No nombrar una causa cuando la evidencia es insuficiente o contradictoria (OBJ-3).
- No afirmar que no hubo débito cuando el trace muestra lo contrario.

## What Changes
- El diagnóstico de una operación fallida por AM04 devuelve causa, eventos citados, recomendación y evidencia de la recomendación.
- Una operación fallida con evidencia insuficiente o contradictoria recibe la causa "no concluyente".
- Una operación que este ticket no cubre recibe un aviso explícito de caso no cubierto, sin diagnóstico.

### Relación con el PRD

| Requisito | Origen en `PRD.md` |
|---|---|
| FR-01 | RF-05 y RF-06; AC-06 y AC-07, fila "fondos insuficientes" |
| FR-02 | RF-07; AC-08 y AC-17, fila "fondos insuficientes" |
| FR-03 | RF-08 (a), operación fallida; AC-19 |
| FR-04 | RF-08 (b); AC-18 |
| FR-05 | Decisión funcional aprobada que amplía el PRD (ver abajo) |
| FR-06 | Límite temporal de este ticket; respeta "no diagnosticar operaciones sin fallo" |
| NFR-01 | RNF-04, sobre las operaciones de prueba de este ticket |

### Decisión funcional aprobada (FR-05): AM04 con movimiento de dinero en el trace

El PRD asigna a todo AM04 la recomendación "Avisar al cliente que no tenía saldo. No se debitó
nada". Si el trace también tiene un débito, una reversa o una acreditación, esa frase es falsa.

Aprobado por la usuaria el 2026-12-28, como ampliación del PRD:

- La causa es "no concluyente" y no se afirma que no hubo débito.
- Se citan el rechazo AM04 y los movimientos de dinero que lo contradicen. El PRD solo prevé citar eventos clave en conflicto.
- Se usa la recomendación de evidencia contradictoria del PRD.
- Los eventos citados conservan el orden en que aparecen en el trace. Vale también para FR-04.

## Out of Scope
- Diagnosticar las causas "cuenta incorrecta" (AC01) y "timeout" (AB05).
- Los mensajes del PRD para operaciones OK o pendientes, y el plazo de espera (RF-09 y RF-10).
- Generar, listar, buscar o mostrar operaciones (RF-01 a RF-04).
- Acceso al diagnóstico por pantalla o por API.
- Guardar operaciones o diagnósticos.
- Modificar `PRD.md`.

## Dependencies
- `PRD.md`: definiciones de operación, evento, evento clave, trace y diagnóstico, y textos de causa y recomendación.
- Ninguna otra funcionalidad ni servicio externo. RF-01 todavía no existe, así que los criterios se verifican con operaciones simuladas fijas, sin datos personales reales (RNF-03).

## Risks and Mitigations
- Confundir "no cubierto" con "no concluyente": un trace con un único rechazo AC01 o AB05 sí prueba una causa, por eso se avisa que el caso no está cubierto (FR-06).
- `PRD.md` no incluye la regla de FR-05: la decisión queda registrada en este documento. Por ahora no se abre otro ticket para actualizarlo.

## Impact
- Affected specs: diagnostico (nueva)
