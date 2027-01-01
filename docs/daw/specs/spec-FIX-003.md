# Spec FIX-003: resumen del M7 e índice de los hitos del curso

| Campo | Valor |
|-------|-------|
| Ticket | FIX-003 |
| Tier | FIX |
| RCA | docs/daw/specs/rca-FIX-003.md |
| Date | 2027-01-01 |
| Spec loops | 1 |
| Loops since last human decision | 0 |

Es una spec con un bloque, y no un fix-plan, porque F-VER-08 exige la cobertura que DAW mide por bloque. Así se
resolvió en FIX-002, con autorización de Carina.

**Ciclo 1:** la primera versión usaba tests que ya pasaban. DAW exige ver los del bloque en rojo antes de escribir
sus archivos, y Carina autorizó agregar `tests/test_documentacion.py`.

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
6. `tests/test_documentacion.py` — crear los tests de la documentación, antes que los pasos 1 a 5 (FR-05).

`CHANGELOG.md` se actualiza en CLOSEOUT, como pide DAW.

NFR-01: ningún paso toca otros archivos. Se comprueba con `git diff --name-only origin/main...HEAD`.

## Dependencies between steps

El paso 6 va primero y debe quedar en rojo. El paso 1 enlaza el documento que crea el paso 4. Los demás son
independientes. Hay un solo bloque, sin dependencias.

## Error handling

- Resumen faltante o tema sin enlace a su evidencia — el control informa cuál y el cambio no se commitea.
- Reflexión distinta de la versión de `a24cddc` — el control informa la sección y el cambio no se commitea.
- Commit inexistente o enlace externo roto — el control informa cuál y el cambio no se commitea.
- Módulo faltante en el índice, o M3 y M4 sin "Pendiente de confirmación" — el control lo informa y el cambio no se commitea.

## Tests

Los tres primeros los cubre `tests/test_documentacion.py`, que corre en el CI. Los demás son controles documentales
de una sola vez: usan la red o comparan con un commit fijo. Su resultado queda en `docs/daw/reports/tests-FIX-003.md`.

- [ ] **Regression test** — el resumen y el índice faltantes dan error ANTES del fix y pasan DESPUÉS (AC-07).
- [ ] Un enlace interno roto da error (AC-08).
- [ ] Un hito con más de un commit posible y sin "Pendiente de confirmación" da error (AC-09).
- [ ] Una reflexión distinta de la de `a24cddc` da error: se comparan las cinco, carácter por carácter (AC-03).
- [ ] Un commit inexistente o un enlace externo roto da error: se consulta GitHub (AC-05).
- [ ] Un resumen que no diga quién lo redactó o que L13 está pendiente da error (AC-01, AC-02).
- [ ] M3 o M4 con una certeza inválida, o un tag con un estado distinto del real, da error (AC-04, AC-06).

## Block 1 — Documentación de los hitos del curso

**Files**
- `tests/test_documentacion.py` (new) — paso 6
- `docs/aprendizajes-m7.md` (modified) — pasos 1 a 3
- `docs/hitos-del-curso.md` (new) — pasos 4 y 5

**Logic**
Los tests leen los dos documentos del disco, sin red. Comprueban lo mínimo: que estén los ocho temas, los módulos
M1 a M7 y los enlaces internos. Aceptan temas, módulos y texto nuevos. No fijan qué módulos están pendientes ni
el estado de L13, para no fallar cuando se confirmen o se completen.

Los casos de error alteran una copia en memoria del documento real. Así, cada test falla mientras el documento no
existe y demuestra después que detecta el problema.

**Error handling**
- Documento, tema o módulo faltante — el test falla y nombra el faltante.
- Enlace interno roto — el test falla y nombra el enlace.
- Hito pendiente sin identificar — el test falla y nombra el módulo.

**Required tests**
- [ ] `tests/test_documentacion.py::test_resumen_con_los_ocho_temas` — AC-07
- [ ] `tests/test_documentacion.py::test_tema_faltante_rechazado` — un tema faltante da error, AC-07
- [ ] `tests/test_documentacion.py::test_hitos_de_m1_a_m7` — AC-07
- [ ] `tests/test_documentacion.py::test_hito_faltante_rechazado` — un módulo faltante da error, AC-07
- [ ] `tests/test_documentacion.py::test_hito_pendiente_sin_identificar_rechazado` — la certeza inválida da error, AC-09
- [ ] `tests/test_documentacion.py::test_enlaces_internos_validos` — AC-08
- [ ] `tests/test_documentacion.py::test_enlace_interno_roto_rechazado` — un enlace roto da error, AC-08
- [ ] `tests/test_documentacion.py::test_ampliaciones_aceptadas` — un tema nuevo y el M8 no dan error, AC-10

**Completion criterion**
`daw test red 1` registra los ocho tests en rojo antes de escribir los documentos, y `daw test green 1`, en verde
después. F-VER-08 informa la cobertura medida y los controles documentales dan 0 fallas.

## Regression risk

Bajo. La aplicación no cambia. El test nuevo corre en el CI: si alguien quita un tema, un módulo o un archivo
enlazado, ese Pull Request queda en rojo, que es lo buscado. Editar `docs/aprendizajes-m7.md` vence el recibo de
tests de FIX-002 (`test-green-1.json`), que guarda su huella. Fue válido para su ticket, ya cerrado e integrado;
sus registros no se modifican.

## Rollback plan *(mandatory)*

- Steps: trivial: revertir el merge con un commit nuevo (`git revert`), sin reescribir el historial.
- Indicators: una reflexión cambió, o una fila del índice afirma una entrega sin evidencia.
