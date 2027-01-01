# Spec FIX-003: resumen del M7 e índice de los hitos del curso

| Campo | Valor |
|-------|-------|
| Ticket | FIX-003 |
| Tier | FIX |
| RCA | docs/daw/specs/rca-FIX-003.md |
| Date | 2027-01-01 |
| Spec loops | 0 |
| Loops since last human decision | 0 |

Es una spec con un bloque, y no un fix-plan, porque F-VER-08 exige la cobertura que DAW mide por bloque. Así se
resolvió en FIX-002, con autorización de Carina.

## Problem

`docs/aprendizajes-m7.md` documenta las lecciones por separado y no dice que L13 está pendiente. Tampoco hay un
documento que indique qué commit corresponde a cada módulo del curso.

## Root cause

Cada sección se escribió con su ticket y ninguno tuvo a cargo el documento completo. Del M1 al M5 se usó un
repositorio por etapa, sin tags ni registro de la entrega.

## Solution — steps

1. `docs/aprendizajes-m7.md` — agregar la sección "Resumen integrador del M7" después de L11, con los ocho temas y un enlace a la evidencia de cada uno. Indica que la redactó la IA (FR-01).
2. `docs/aprendizajes-m7.md` — agregar en ese resumen el estado de L13: pendiente (FR-01).
3. `docs/aprendizajes-m7.md` — no tocar ninguna otra línea, para conservar las reflexiones (FR-02).
4. `docs/hitos-del-curso.md` — crear el índice del M1 al M7, con repositorio, commit, evidencia y certeza (FR-03).
5. `docs/hitos-del-curso.md` — describir la estrategia de versiones y qué tags todavía no existen (FR-04).

`CHANGELOG.md` se actualiza en CLOSEOUT, como pide DAW.

NFR-01: ningún paso toca otros archivos. Se comprueba con `git diff --name-only origin/main...HEAD`.

## Dependencies between steps

El paso 1 enlaza el documento que crea el paso 4. Los demás son independientes. Hay un solo bloque, sin
dependencias.

## Error handling

- Resumen faltante o tema sin enlace a su evidencia — el control informa cuál y el cambio no se commitea.
- Reflexión distinta de la versión de `a24cddc` — el control informa la sección y el cambio no se commitea.
- Commit inexistente o enlace roto — el control informa cuál y el cambio no se commitea.
- Módulo faltante en el índice, o M3 y M4 sin "Pendiente de confirmación" — el control lo informa y el cambio no se commitea.

## Tests

Son controles documentales: no los corre pytest ni los mide DAW. Su resultado queda en
`docs/daw/reports/tests-FIX-003.md`.

- [ ] **Regression test** — busca el resumen faltante: no lo encuentra y da error ANTES del fix, lo encuentra con sus ocho temas y pasa DESPUÉS (AC-01, AC-02).
- [ ] Una reflexión distinta de la de `a24cddc` da error: se comparan las cinco, carácter por carácter (AC-03).
- [ ] Un commit inexistente o un enlace roto da error: se consultan GitHub y sus API (AC-05).
- [ ] Un módulo faltante, o una certeza inválida en M3 o M4, da error (AC-04).
- [ ] Una versión faltante en la estrategia, o un tag descripto con un estado distinto del real, da error (AC-06).

## Block 1 — Documentación de los hitos del curso

**Files**
- `docs/aprendizajes-m7.md` (modified) — pasos 1 a 3
- `docs/hitos-del-curso.md` (new) — pasos 4 y 5

**Logic**
Agrega la documentación, sin tocar la aplicación. DAW corre estos tests y las dos suites completas, y mide la
cobertura total. Los tests ya existían: comprueban el comando que mide, no el texto de los documentos. Por eso
no hay un `daw test red` previo: el antes y el después los muestra el control de regresión documental.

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

Bajo. Ningún test, script ni workflow lee estos documentos. Editar `docs/aprendizajes-m7.md` vence el recibo de
tests de FIX-002 (`test-green-1.json`), que guarda su huella. Fue válido para su ticket, ya cerrado e integrado;
sus registros no se modifican.

## Rollback plan *(mandatory)*

- Steps: trivial: revertir el merge con un commit nuevo (`git revert`), sin reescribir el historial.
- Indicators: una reflexión cambió, o una fila del índice afirma una entrega sin evidencia.
