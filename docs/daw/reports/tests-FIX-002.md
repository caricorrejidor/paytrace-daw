# Test run FIX-002

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run --locked python scripts/pruebas.py` |
| Total | 302 |
| Passed | 302 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `uv run --locked ruff check .`, `npm --prefix frontend run lint` y `npm --prefix frontend run typecheck`: sin errores |

El 2027-01-01, en el equipo de desarrollo. Son 256 tests del servidor y 46 de la pantalla. La aplicación no
cambia en este ticket, así que la suite comprueba que todo siga igual, no el contenido de los documentos.

## Failures
(none)

## Skips
(none)

## Controles documentales

El cambio es solo documental y no agrega tests al código. Estos controles los hizo un script temporal de la IA,
de solo lectura, que no se versiona porque compara con la conversación y el registro local.

| Test del plan | Antes | Después |
|---|---|---|
| Test 1, regresión: reflexiones pendientes | 5, falla | 0, pasa |
| Test 2: cada reflexión igual al mensaje original de Carina | falla: no estaban | 5 de 5 iguales |
| Test 3: fecha, merge, CI, comentario y enlaces de cada cierre | falla: no estaban | 12 de 12 comprobaciones |
| Test 4: mejora del CI registrada | 0 filas, falla | 1 fila, pasa |
| Test 5: las dos suites | | 302 de 302 |

- La comparación del Test 2 ignora solo los saltos de línea y las marcas de cita. En L11 considera la frase que
  Carina corrigió después: "que evalué y confirmé".
- El Test 1 se puede repetir con `grep -c "Carina:\*\* pendiente" docs/aprendizajes-m7.md`.
- Para comprobar que el control detecta errores, se alteraron copias temporales: una palabra de L5, la fecha de
  FEAT-003, el enlace de FEAT-004 y la fila del CI. Detectó los cuatro.

## Observaciones

- Las suites, el estilo, los tipos y los controles documentales se repitieron después del ciclo correctivo, que
  precisó dos atribuciones y el alcance de una nota del SAST. Mismos resultados.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
