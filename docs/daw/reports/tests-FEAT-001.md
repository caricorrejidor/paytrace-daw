# Test run FEAT-001

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 |
| Command | `uv run pytest` |
| Total | 59 |
| Passed | 59 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | no ejecutado: AGENTS.md declara Ruff como "por incorporar" y no hay type checker configurado |

Python 3.12.16, código del commit `f18e38d`. Son 10 tests con 59 casos: 57 en
`tests/test_diagnostico.py` y 2 en `tests/test_dominio.py`.

La cobertura se obtuvo de `coverage.json` con el comando de la sección "Final verification" de la
spec: 61 de 61 líneas, 10 de 10 ramas y 2 de 2 funciones de `app/`.

## Failures
(none)

## Skips
(none)
