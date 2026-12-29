# Test run FEAT-002

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run pytest` y `npm --prefix frontend test` |
| Total | 172 |
| Passed | 172 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `tsc --noEmit` en `frontend/`: sin errores. En Python no se ejecutó: AGENTS.md declara Ruff como "por incorporar" y no hay type checker configurado |

Python 3.12.16 y Node 22.23.4, con el código del commit `20c4118`.

| Suite | Casos | Líneas | Ramas | Funciones |
|---|---|---|---|---|
| Python, `app/` | 146 | 201 de 201 | 42 de 42 | 18 de 18 |
| Pantalla, `frontend/src/` | 26 | 107 de 107 | 107 de 107 | 44 de 44 |

La cobertura de Python sale de `coverage.json`. La de la pantalla, del resumen de Vitest, que no
incluye `src/main.tsx`: ese archivo solo monta la aplicación.

## Failures
(none)

## Skips
(none)

## Observaciones

- Pytest muestra un aviso de Starlette: su cliente de pruebas con `httpx` está en desuso y propone
  `httpx2`. No afecta los resultados ni la aplicación.
- La cobertura mide qué código se ejecuta, no todo lo que se comprueba. Los tests no verifican el
  ícono de rechazo ni el de reversa, el tope de altura entre eventos ni que "Volver a operaciones"
  descarte un pedido en curso.
