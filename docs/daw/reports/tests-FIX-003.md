# Test run FIX-003

| Field | Value |
|---|---|
| Runner | pytest 9.2.0 y vitest 5.1.2 |
| Command | `uv run --locked python scripts/pruebas.py` |
| Total | 341 |
| Passed | 341 |
| Failed | 0 |
| Skipped | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `uv run --locked ruff check .`, `npm --prefix frontend run lint` y `npm --prefix frontend run typecheck`: sin errores |

El 2027-01-01, en el equipo de desarrollo. Son 295 tests del servidor y 46 de la pantalla. El ticket agrega 39
casos en `tests/test_documentacion.py`.

## Failures
(none)

## Skips
(none)

## Rojo y verde

| Momento | Resultado |
|---|---|
| `daw.py test red 1`, antes de escribir los documentos | Los ocho tests del Block 1 fallan. Recibo `test-red-1.json` |
| Primera versión de los documentos | 24 de 24 casos pasan |
| Casos sobre enlaces a secciones, antes de programar esa comprobación | 2 fallan |
| Casos de la primera revisión, antes de corregir el test | 10 fallan |
| Ampliaciones de la segunda revisión, antes de corregir el test | 8 de 16 variantes no dan lo esperado |
| Casos del módulo repetido y de dos tablas de módulos, antes de corregir el test | 1 falla en cada uno |
| `daw.py test green 1`, con la versión final | Pasan los ocho tests y las dos suites. Recibo `test-green-1.json` |

El recibo rojo es de la primera versión del test. Por eso la versión final también se corrió en una copia temporal
sin los documentos: fallan los 39 casos.

## Revisiones

Las hicieron dos agentes de IA que no escribieron el cambio. No son una revisión humana.

| Revisión | Hallazgos | Resultado |
|---|---|---|
| Cumplimiento de la spec | 10: uno medio y nueve bajos | Aprobada. Se corrigieron; quedan dos límites, abajo |
| Calidad | 6: uno alto, dos medios y tres bajos | Rechazada en la primera vuelta. Se corrigieron y la segunda aprobó, con 2 bajos |

- El hallazgo medio de la primera: el índice no aclaraba que el commit del M5 no está en `main`.
- El hallazgo alto de la segunda: agregar el M8 real hacía fallar el test, contra AC-10.

Límites conocidos: el test no revisa los enlaces por referencia, en HTML o con espacios en el destino, y toma como
enlaces reales los ejemplos en bloques de código indentados o con `~~~`. Los revisores no volvieron a leer el
último ajuste, que detecta módulos repetidos, acepta dos tablas y declara ese límite.

## Ampliaciones probadas

Un script temporal alteró copias del repositorio:

- **Deben pasar, y pasan las 11:** sin cambios, M8 real, M8 y M9 pendientes o vacíos, tema nuevo con los demás
  renumerados, temas sin número, columna nueva, otra tabla antes o después, ejemplo de enlace en código, M3
  confirmado y L13 completa.
- **Deben fallar, y fallan las 5:** M3 sin identificar como pendiente, M7 quitado, un tema quitado y dos formas de
  enlace roto.

## Medición de DAW

DAW leyó `coverage/lcov.info`: 100 % de líneas, ramas y funciones. Es la cobertura de la aplicación y de los
scripts. El cambio no agrega líneas medibles, porque los tests no se miden. DAW no pudo medir la base de
comparación: la corre en una copia sin las dependencias de la pantalla. Es un aviso, no un bloqueo.

## Controles documentales

Los corrió un script temporal de la IA, de solo lectura. No se versiona porque usa la red o compara con un commit
fijo.

| Test de la spec | Antes | Después |
|---|---|---|
| Tests 1 a 3: los de `tests/test_documentacion.py` | fallan | pasan |
| Test 4: las cinco reflexiones, iguales a `a24cddc` | iguales | iguales, sin ninguna línea anterior cambiada |
| Test 5: commits y enlaces externos | falla: no estaban | todos responden |
| Test 6: quién redactó el resumen y L13 pendiente | falla: no estaba | pasa |
| Test 7: M3, M4 y el estado de los cuatro tags | falla: no estaban | pasa; los tags se compararon con GitHub |

Para comprobar que el control detecta errores, se alteraron copias temporales: una palabra de L5, un commit, la
certeza de M3, el estado de `curso-m7-base` y el de L13. Detectó los cinco.

## Observaciones

- Los enlaces externos se comprobaron con la sesión de GitHub de Carina. Ninguno apunta a un repositorio privado.
- Pytest muestra el aviso ya conocido de Starlette sobre `httpx`. No afecta los resultados.
