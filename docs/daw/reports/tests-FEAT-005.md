# Test run FEAT-005

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run --locked python scripts/pruebas.py` |
| Total | 419 |
| Passed | 419 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `uv run --locked ruff check .`, `npm --prefix frontend run lint`, `npm --prefix frontend run typecheck` y `npm --prefix frontend run build`: sin errores |

El 2027-01-02, en el equipo de desarrollo, sobre el commit `680e2c0`. Las corridas en GitHub se registran en el Pull
Request.

| Suite | Casos | Líneas | Ramas |
|---|---|---|---|
| Python, `app/` y `scripts/` | 373 | 344 de 344 | 80 de 80 |
| Pantalla, `frontend/src/` | 46 | 149 de 149 | 159 de 159 |

El ticket no agrega líneas de la aplicación, así que DAW no tiene líneas nuevas para medir.

## Failures
(none)

## Skips
(none)

## Tests del ticket

| Bloque | Tests | Evidencia en rojo |
|---|---|---|
| 1 | 7 de la spec | Los siete fallaron porque faltaban `seguridad.yml` y `.gitleaks.toml` |
| 2 | 2 de la spec | Los dos fallaron porque faltaba `dependabot.yml` |
| 3 | 4 de la spec y 1 adicional | Los cuatro fallaron con los documentos sin cambiar. El adicional falló con una reflexión que decía "Pendiente" |

Dos casos se sumaron después del recibo en rojo de DAW: el que protege el recorrido previo del historial, en el bloque
1, y el test adicional del bloque 3. Su rojo lo informó el implementador y lo reprodujo otro agente.

## Comprobaciones fuera de la suite

- Los pasos del check Secretos se extrajeron del workflow y se corrieron en el equipo: la descarga, los nueve casos de
  la autoprueba y la búsqueda terminaron como se esperaba.
- La autoprueba falla cuando se debilita el control: se probaron siete variantes.
- Con el historial dañado a propósito, la búsqueda termina con error.
- GitHub rechazó un token ficticio en una rama de prueba. El detalle está en `docs/aprendizajes-m7.md`, sección L13.

## Observaciones

- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
