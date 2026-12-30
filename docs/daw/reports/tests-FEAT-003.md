# Test run FEAT-003

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run --locked python scripts/pruebas.py` |
| Total | 277 |
| Passed | 277 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `uv run --locked ruff check .`, `npm --prefix frontend run lint` y `npm --prefix frontend run typecheck`: sin errores |

Python 3.12.16 y Node 22.23.4, el 2026-12-30, en el equipo de desarrollo. Las corridas en GitHub se
registran al abrir el Pull Request.

| Suite | Casos | Líneas | Ramas | Funciones |
|---|---|---|---|---|
| Python, `app/` | 251 en total | 201 de 201 | 42 de 42 | 18 de 18 |
| Python, `scripts/` | incluidos arriba | 126 de 126 | 36 de 36 | 13 de 13 |
| Pantalla, `frontend/src/` | 26 | 100 % | 100 % | 100 % |

El ticket suma 21 tests: 3 en `tests/test_calidad.py`, 12 en `tests/test_pruebas.py` y 6 en
`tests/test_ci.py`. Con sus variantes son 83 casos.

## Failures
(none)

## Skips
(none)

## Observaciones

- DAW contaba dos veces cada función en el reporte de coverage.py 7 y medía 50 %. `tests/conftest.py`
  convierte el formato sin cambiar los datos.
- `tests/test_ci.py` compara el workflow con el texto esperado. No comprueba cómo lo ejecuta GitHub.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
