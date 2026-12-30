# Test run FEAT-004

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run --locked python scripts/pruebas.py` |
| Total | 295 |
| Passed | 295 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `uv run --locked ruff check .`, `npm --prefix frontend run lint` y `npm --prefix frontend run typecheck`: sin errores |

El 2026-12-30, en el equipo de desarrollo. Las corridas en GitHub se registran al abrir el Pull
Request.

| Suite | Casos | Líneas | Ramas | Funciones |
|---|---|---|---|---|
| Python, `app/` | 256 en total | 218 de 218 | 44 de 44 | 19 de 19 |
| Python, `scripts/` | incluidos arriba | 126 de 126 | 36 de 36 | 13 de 13 |
| Pantalla, `frontend/src/` | 39 | 140 de 140 | 140 de 140 | 63 de 63 |

DAW midió por su cuenta las líneas que cambia el ticket: 53 de 53.

## Failures
(none)

## Skips
(none)

## Observaciones

- La pantalla se revisó además en un navegador, a 1440, 1320, 1024, 390 y 320 px: sin desborde ni
  texto cortado, con clic en toda la fila y foco visible. Es una comprobación manual, fuera de la suite.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
