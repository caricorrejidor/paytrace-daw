# Test run FEAT-004

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run --locked python scripts/pruebas.py` |
| Total | 299 |
| Passed | 299 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `uv run --locked ruff check .`, `npm --prefix frontend run lint` y `npm --prefix frontend run typecheck`: sin errores |

El 2026-12-30, en el equipo de desarrollo, con las correcciones de la review (`641d3f5`). Las corridas en
GitHub están en el Pull Request #7.

| Suite | Casos | Líneas | Ramas | Funciones |
|---|---|---|---|---|
| Python, `app/` | 256 en total | 218 de 218 | 44 de 44 | 19 de 19 |
| Python, `scripts/` | incluidos arriba | 126 de 126 | 36 de 36 | 13 de 13 |
| Pantalla, `frontend/src/` | 43 | 140 de 140 | 140 de 140 | 63 de 63 |

DAW midió por su cuenta las líneas que cambia el ticket: 53 de 53.

## Failures
(none)

## Skips
(none)

## Observaciones

- La pantalla se revisó además en un navegador, en 11 anchos de 1920 a 320 px: lista y
  operación juntas desde 1100 px, sin desborde, texto cortado ni texto menor a 14 px, con clic en toda la
  fila y foco visible. Es una comprobación manual, fuera de la suite.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
