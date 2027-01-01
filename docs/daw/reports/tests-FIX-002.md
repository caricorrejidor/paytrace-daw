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

## Medición de DAW

`python3 .daw/scripts/daw.py test green 1` corrió los tres tests del Block 1 y las dos suites, y leyó
`coverage/lcov.info`: 493 de 493 líneas, 239 de 239 ramas y 98 de 98 funciones. El cambio no agrega líneas de
código, así que el resultado mide la aplicación, no los documentos. DAW no pudo medir la base de comparación:
la corre en una copia sin las dependencias de la pantalla. Es un aviso, no un bloqueo.

## Controles documentales

El cambio es solo documental y no agrega tests al código. Estos controles los hizo un script temporal de la IA,
de solo lectura, que no se versiona porque compara con la conversación y el registro local.

| Test de la spec | Antes | Después |
|---|---|---|
| Test 4, regresión: reflexiones pendientes | 5, falla | 0, pasa |
| Test 5: cada reflexión igual al mensaje original de Carina | falla: no estaban | 5 de 5 iguales |
| Test 6: fecha, merge, CI, comentario y enlaces de cada cierre | falla: no estaban | 12 de 12 comprobaciones |
| Test 7: mejora del CI registrada | 0 filas, falla | 1 fila, pasa |
| Tests 1 a 3: los del Block 1, en pytest | ya pasaban | pasan |
| Las dos suites | | 302 de 302 |

- La comparación del Test 5 ignora solo los saltos de línea y las marcas de cita. En L11 considera la frase que
  Carina corrigió después: "que evalué y confirmé".
- El Test 4 se puede repetir con `grep -c "Carina:\*\* pendiente" docs/aprendizajes-m7.md`.
- Para comprobar que el control detecta errores, se alteraron copias temporales: una palabra de L5, la fecha de
  FEAT-003, el enlace de FEAT-004 y la fila del CI. Detectó los cuatro.

## Observaciones

- Las suites, el estilo, los tipos y los controles documentales se repitieron después de cada ciclo correctivo:
  uno precisó dos atribuciones y el otro agregó la spec. Mismos resultados.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
