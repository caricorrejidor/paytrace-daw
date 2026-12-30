# Fix-plan FIX-001: licencias y atribuciones de terceros, y `.gitignore`

| Campo | Valor |
|-------|-------|
| Ticket | FIX-001 |
| Tier | FIX |
| RCA | docs/daw/specs/rca-FIX-001.md |
| Date | 2026-12-30 |
| Spec loops | 0 |
| Loops since last human decision | 0 |

## Problem

El repositorio redistribuye DAW 0.57.1 sin su `LICENSE` ni su `NOTICE`, y `.gitignore` permite
versionar por error archivos de secretos.

## Root cause

El instalador de DAW no dejó los textos legales y el PR que lo incorporó no revisó los términos de
redistribución. `.gitignore` solo cubre archivos generados por las herramientas del proyecto.

## Solution — steps

1. `tests/test_licencias.py` (nuevo) — tests de FR-01, FR-02 y FR-03. Se escriben primero y se comprueba que fallan.
2. `licenses/daw/LICENSE` y `licenses/daw/NOTICE` (nuevos) — copias exactas del commit `fdf8fcb931d1de0ad8b61b816af225f90489856a` de `DiluxOne/dilux-agentic-workflow` (FR-01).
3. `THIRD_PARTY_NOTICES.md` (nuevo) — titular, versión, origen, licencia, ubicación y texto de licencia de DAW e IBM Plex (FR-02). Para DAW, ubica `.daw/`, `.claude/`, `.daw-installed.json`, `CLAUDE.md` y los bloques de DAW en `AGENTS.md` y `.gitignore`; nombra los 5 agentes cuyo encabezado adaptó el instalador, no PayTrace. Aclara que PayTrace todavía no tiene licencia propia.
4. `.gitignore` (modificado) — agrega al final, fuera del bloque de DAW y en este orden: `.env`, `.env.*`, `!.env.example`, `*.pem` y `*.key` (FR-03).

`CHANGELOG.md` se actualiza en CLOSEOUT, como pide DAW.

NFR-01: ningún paso toca `.daw/`, `.claude/`, `app/`, `frontend/`, `AGENTS.md` ni los registros de
FEAT-001 y FEAT-002. Se comprueba con `git diff --name-only origin/main`.

## Dependencies between steps

El paso 1 va primero, para ver los tests en rojo. El paso 3 cita los archivos del paso 2. El paso 4
es independiente.

## Error handling

- Texto legal faltante o alterado — el test compara su SHA-256 con el del original y nombra el archivo.
- Ruta faltante en las atribuciones — el test nombra la ruta citada que no existe.

## Tests

- [ ] **Regression test** `test_secretos_ignorados` — `.env`, `.env.local`, `*.pem` y `*.key`, en la raíz y en subcarpetas: falla ANTES del fix y pasa DESPUÉS (AC-04).
- [ ] **Regression test** `test_texto_legal_faltante_o_alterado` — los dos textos de DAW son los originales: falla ANTES y pasa DESPUÉS (AC-01).
- [ ] `test_env_example_versionable` — `.env.example` no queda ignorado, en la raíz ni en subcarpetas (AC-05). Ya pasa antes del fix.
- [ ] `test_atribuciones_completas` — las secciones de DAW e IBM Plex tienen los seis datos (AC-02).
- [ ] `test_ruta_faltante_en_atribuciones` — toda ruta citada existe (AC-02).
- [ ] `test_agentes_adaptados` — el documento nombra los 5 agentes (AC-03).

Los tests de `.gitignore` usan una copia en un repositorio temporal, aislada de la configuración
global de Git.

## Regression risk

Bajo. La aplicación no cambia y ningún archivo versionado coincide con los patrones nuevos.

## Rollback plan *(mandatory)*

- Steps: trivial: revertir el merge con un commit nuevo (`git revert`), sin reescribir el historial. Si el repositorio ya es público, conservar las licencias de DAW.
- Indicators: `.gitignore` oculta un archivo que debe versionarse, o un texto legal no coincide con su original.
