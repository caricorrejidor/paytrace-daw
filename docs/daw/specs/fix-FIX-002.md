# Fix-plan FIX-002: completar la documentación de cierre del M7

| Campo | Valor |
|-------|-------|
| Ticket | FIX-002 |
| Tier | FIX |
| RCA | docs/daw/specs/rca-FIX-002.md |
| Date | 2027-01-01 |
| Spec loops | 0 |
| Loops since last human decision | 0 |

## Problem

`docs/aprendizajes-m7.md` tiene cinco reflexiones pendientes y no registra los cierres de FEAT-003 y
FEAT-004. `docs/mejoras-futuras.md` no incluye una mejora del CI que la sección L5 da por anotada.

## Root cause

Las reflexiones se entregaron después de integrar los PR #6 y #7. DAW no commitea el cierre, porque ocurre
después del gate `pr`. El hallazgo H-1 de `docs/daw/reports/verify-FEAT-003.md` no se trasladó a
`docs/mejoras-futuras.md` cuando ese archivo se creó, en FEAT-004.

## Solution — steps

1. `docs/aprendizajes-m7.md` — reemplazar las cinco marcas "**Reflexión de Carina:** pendiente." por el texto aprobado de cada sección, como cita (`>`), sin cambiar palabras ni signos (FR-01).
2. `docs/aprendizajes-m7.md` — agregar al final la sección "Registros de cierre en DAW", con la fecha, el merge, el CI de `main` y el comentario de cierre de FEAT-003 y FEAT-004. Aclara por qué los `state.json` siguen en `CLOSEOUT` y qué hizo la IA (FR-02).
3. `docs/mejoras-futuras.md` — agregar en "Sin prioridad asignada" una fila con origen FEAT-003, H-1, sobre el script `test` de la pantalla y los otros valores que nombra ese hallazgo (FR-03).
4. `docs/aprendizajes-m7.md`, sección L5 — que "Quedó anotado para otro ticket" diga dónde: `docs/mejoras-futuras.md` (FR-03).

`CHANGELOG.md` se actualiza en CLOSEOUT, como pide DAW.

NFR-01: ningún paso toca otros archivos. Se comprueba con `git diff --name-only origin/main...HEAD`.

## Dependencies between steps

El paso 4 cita la fila del paso 3. Los demás son independientes.

## Error handling

- Reflexión pendiente o distinta del texto aprobado — el control informa la sección y el cambio no se commitea.
- Enlace de cierre roto, o dato distinto del registro local o de GitHub — el control informa cuál y el cambio no se commitea.
- Mejora del CI faltante en la lista — el control lo informa y el cambio no se commitea.

## Tests

El cambio es solo documental, así que no se agregan tests al código. Los controles se ejecutan antes y
después del fix, y su comando y resultado quedan en `docs/daw/reports/tests-FIX-002.md`.

- [ ] **Regression test** — cuenta las reflexiones pendientes: da 5 y falla ANTES del fix, da 0 y pasa DESPUÉS (AC-02).
- [ ] Una reflexión con texto distinto del aprobado da error: se comparan las cinco, ignorando solo saltos de línea y marcas de cita (AC-01).
- [ ] Un enlace roto o un dato de cierre inválido da error: se consultan GitHub, Git y `.daw-journal.jsonl` (AC-03, AC-04).
- [ ] La fila de FEAT-003 faltante en `docs/mejoras-futuras.md` da error (AC-05).
- [ ] Las dos suites completas siguen en verde, sin cambios en la aplicación.

## Regression risk

Bajo. Ningún test, script ni workflow lee estos documentos. Editar `docs/mejoras-futuras.md` vence cuatro
recibos de tests de FEAT-004, que guardan su huella. Ese ticket ya está cerrado e integrado y sus registros no
se modifican.

## Rollback plan *(mandatory)*

- Steps: trivial: revertir el merge con un commit nuevo (`git revert`), sin reescribir el historial.
- Indicators: una reflexión no coincide con el texto de Carina, o un enlace de cierre lleva a otro registro.
