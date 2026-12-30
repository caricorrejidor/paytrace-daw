# Test run FIX-001

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run pytest` y `npm --prefix frontend test` |
| Total | 194 |
| Passed | 194 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `tsc --noEmit` en `frontend/`: sin errores. `uvx ruff check app tests`: sin avisos, con las reglas por defecto porque Ruff todavía no está configurado en el proyecto |

Python 3.12.16 y Node 22.23.4, el 2026-12-30.

| Suite | Casos | Líneas | Ramas | Funciones |
|---|---|---|---|---|
| Python, `app/` | 168 | 201 de 201 | 42 de 42 | 18 de 18 |
| Pantalla, `frontend/src/` | 26 | 107 de 107 | 107 de 107 | 44 de 44 |

`tests/test_licencias.py` suma 6 tests con 22 casos. Antes de la corrección fallaban 19 y pasaban los
3 de `.env.example`, como anticipa el plan. Una revisión independiente reprodujo ese resultado.

## Failures
(none)

## Skips
(none)

## Observaciones

- La cobertura mide la aplicación, que no cambia en este ticket.
- Los tests comprueban que los datos de atribución estén completos y que las rutas existan. La
  exactitud de los datos se revisó a mano contra los originales.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
