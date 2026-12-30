# Verification FIX-001

| Field | Value |
|---|---|
| Module | .gitignore, THIRD_PARTY_NOTICES.md, licenses/daw/, tests/test_licencias.py |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `tsc --noEmit` y `uvx ruff check app tests`: limpios. Ruff se ejecutó con las reglas por defecto, porque todavía no está configurado |

Verificación hecha el 2026-12-30 sobre el commit `0c2f624` por un agente que no escribió la
corrección, en un clon limpio. Tests: 194 aprobados (168 de Python y 26 de la pantalla), ninguno
omitido. Cobertura de `app/`: 201 de 201 líneas y 42 de 42 ramas; las 18 funciones se midieron en
CODE. Pantalla: 107 de 107 líneas, 107 de 107 ramas y 44 de 44 funciones.

## Acceptance criteria
- ✅ AC-01 — `test_texto_legal_faltante_o_alterado`; SHA-256 iguales a los originales leídos de GitHub
- ✅ AC-02 — `test_atribuciones_completas` y `test_ruta_faltante_en_atribuciones`
- ✅ AC-03 — `test_agentes_adaptados`; en los 5 agentes solo cambia el encabezado
- ✅ AC-04 — `test_secretos_ignorados`, 12 casos
- ✅ AC-05 — `test_env_example_versionable`, 3 casos
- ✅ NFR-01 — `git diff --name-only origin/main...HEAD`: 0 archivos en las rutas protegidas

## Fix-plan steps
- ✅ Step 1 — `tests/test_licencias.py`, 6 tests con 22 casos
- ✅ Step 2 — `licenses/daw/LICENSE` y `licenses/daw/NOTICE`, idénticos a los originales
- ✅ Step 3 — `THIRD_PARTY_NOTICES.md`, con los datos de DAW e IBM Plex contrastados con su origen
- ✅ Step 4 — `.gitignore`, cinco patrones en el orden pedido y fuera del bloque de DAW

## Fix-plan tests
- ✅ Test 1 — `test_secretos_ignorados`, de regresión: en rojo antes de la corrección
- ✅ Test 2 — `test_texto_legal_faltante_o_alterado`, de regresión: en rojo antes de la corrección
- ✅ Test 3 — `test_env_example_versionable`
- ✅ Test 4 — `test_atribuciones_completas`
- ✅ Test 5 — `test_ruta_faltante_en_atribuciones`
- ✅ Test 6 — `test_agentes_adaptados`

El verificador reprodujo el rojo previo (19 casos en rojo y los 3 de `.env.example` en verde) y sus 6
mutaciones fueron detectadas por el test esperado.

## Tests
- ✅ Sad-path tests: `test_texto_legal_faltante_o_alterado` y `test_ruta_faltante_en_atribuciones`

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — la lógica de negocio no cambia
- ✅ W-VER-03 — sin tests frágiles: pasan solos, en orden inverso y con otra configuración de Git

## Threat model
R-01 y R-03 están mitigados y comprobados con tests. R-02 depende de repetir Gitleaks antes de
publicar el repositorio.

## Hallazgos no bloqueantes

| ID | Severidad | Hallazgo |
|---|---|---|
| H-1 | Baja | El reporte de tests da los totales del rojo previo, pero no la aserción de cada test. El orden en que se escribieron no se puede comprobar desde Git, porque todo está en un commit |
| H-2 | Baja | `daw/tickets/FIX-001/config.json` contiene la ruta local del proyecto. La escribe DAW. Hay que tenerlo en cuenta antes de publicar |
| H-3 | Informativa | Los tests comprueban que los datos de atribución estén, no que sean correctos. Hoy lo son: se contrastaron a mano |
| H-4 | Informativa | Sigue el aviso conocido de Starlette sobre `httpx`, ajeno a este ticket |
| H-5 | Advertencia | F-VER-07 y F-VER-08: DAW no ejecutó los tests ni midió la cobertura, porque no hay `.daw/config.yml`. Las corridas son las del verificador y las de CODE |

Result: PASSED
