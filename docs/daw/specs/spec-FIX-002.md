# Spec FIX-002: completar la documentación de cierre del M7

| Campo | Valor |
|-------|-------|
| Ticket | FIX-002 |
| Tier | FIX |
| RCA | docs/daw/specs/rca-FIX-002.md |
| Plan inicial | docs/daw/specs/fix-FIX-002.md |
| Date | 2027-01-01 |
| Spec loops | 1 |
| Loops since last human decision | 0 |

## Por qué existe esta spec

F-VER-08 exige la cobertura que DAW mide con `daw test green <bloque>`, y un fix-plan no tiene bloques. Carina
autorizó agregar este documento, con un único bloque. Conserva el alcance, los pasos y los controles del plan
inicial. Desde ahora, los gates evalúan esta spec.

## Problem

`docs/aprendizajes-m7.md` tenía cinco reflexiones pendientes y no registraba los cierres de FEAT-003 y
FEAT-004. `docs/mejoras-futuras.md` no incluía una mejora del CI que la sección L5 daba por anotada.

## Root cause

Las reflexiones se entregaron después de integrar los PR #6 y #7. DAW no commitea el cierre, porque ocurre
después del gate `pr`. El hallazgo H-1 de FEAT-003 no se trasladó a la lista de mejoras.

## Solution — steps

1. `docs/aprendizajes-m7.md` — las cinco reflexiones aprobadas, como cita y sin cambiar palabras ni signos (FR-01).
2. `docs/aprendizajes-m7.md` — la sección "Registros de cierre en DAW", con FEAT-003 y FEAT-004 (FR-02).
3. `docs/mejoras-futuras.md` — la fila con origen FEAT-003, H-1 (FR-03).
4. `docs/aprendizajes-m7.md`, sección L5 — dónde quedó anotada la mejora (FR-03).

Los cuatro ya están implementados y no cambian en este ciclo. `CHANGELOG.md` se actualiza en CLOSEOUT.

NFR-01: ningún paso toca otros archivos. Se comprueba con `git diff --name-only origin/main...HEAD`.

## Dependencies between steps

El paso 4 cita la fila del paso 3. Los demás son independientes. Hay un solo bloque, sin dependencias.

## Error handling

- Reflexión pendiente o distinta del texto aprobado — el control informa la sección y el cambio no se commitea.
- Enlace de cierre roto, o dato distinto del registro local o de GitHub — el control informa cuál y el cambio no se commitea.
- Mejora del CI faltante en la lista — el control lo informa y el cambio no se commitea.

## Tests

Son controles documentales: no los corre pytest ni los mide DAW. Su resultado queda en
`docs/daw/reports/tests-FIX-002.md`.

- [ ] **Regression test** — cuenta las reflexiones pendientes: da 5 y falla ANTES del fix, da 0 y pasa DESPUÉS (AC-02).
- [ ] Una reflexión con texto distinto del aprobado da error (AC-01).
- [ ] Un enlace roto o un dato de cierre inválido da error (AC-03, AC-04).
- [ ] La fila de FEAT-003 faltante en `docs/mejoras-futuras.md` da error (AC-05).

## Block 1 — Documentación de cierre del M7

**Files**
- `docs/aprendizajes-m7.md` (modified) — pasos 1, 2 y 4
- `docs/mejoras-futuras.md` (modified) — paso 3

**Logic**
Completa los dos documentos, sin tocar la aplicación. DAW corre estos tests y las dos suites completas, y
mide la cobertura total. Los tests ya existían: comprueban el comando que mide, no el texto de los documentos.
Por eso no hay un `daw test red` previo: el antes y el después los muestra el control de regresión documental.

**Error handling**
- Una suite en rojo — el comando termina con error y DAW no escribe el recibo.
- Cobertura por debajo del 80 % — el comando termina con error y DAW no escribe el recibo.
- Informe de cobertura faltante — el comando termina con error y no hay medición.

**Required tests**
- [ ] `tests/test_pruebas.py::test_suite_fallida_termina_con_error` — una suite fallida da error
- [ ] `tests/test_pruebas.py::test_cobertura_insuficiente_rechazada` — la cobertura insuficiente se informa como error
- [ ] `tests/test_pruebas.py::test_reporte_faltante_es_error` — un informe faltante da error

**Completion criterion**
`daw test green 1` termina bien, F-VER-08 informa la cobertura medida y los controles documentales dan 0 fallas.

## Regression risk

Bajo. Ningún test, script ni workflow lee estos documentos. Editar `docs/mejoras-futuras.md` vence cuatro
recibos de tests de FEAT-004, ya cerrado; sus registros no se modifican.

## Rollback plan *(mandatory)*

- Steps: trivial: revertir el merge con un commit nuevo (`git revert`), sin reescribir el historial.
- Indicators: una reflexión no coincide con el texto de Carina, o un enlace de cierre lleva a otro registro.
