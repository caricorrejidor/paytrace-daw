# Decisiones de implementación — FEAT-003

El ticket corre en modalidad `minimal`. Las decisiones técnicas las tomó Claude dentro de la
autorización escrita de la usuaria del 2026-12-30; ella no las revisó una por una.

| Decisión | Decidió | Fecha | Bloque |
|---|---|---|---|
| El test de exclusión de Ruff cubre `.daw/` y también `.claude/` | Claude, por delegación | 2026-12-30 | 1 |
| El test de los scripts de la pantalla exige los comandos exactos, no solo que existan | Claude, por delegación | 2026-12-30 | 1 |
| `.oxlintrc.json` tiene un comentario que remite al ADR-002; Oxlint lo admite, un lector de JSON estricto no | Claude, por delegación | 2026-12-30 | 1 |
| Ningún test detecta si se quita una regla de Oxlint: el cambio se ve en el diff | Claude, por delegación | 2026-12-30 | 1 |
| Un test de pantalla elegido se comprueba por archivo y título, no contando los ejecutados | Claude, por delegación | 2026-12-30 | 2 |
| Los tests dentro de `describe` se eligen por su título, sin el nombre del grupo; hoy no hay ninguno | Claude, por delegación | 2026-12-30 | 2 |
| Con tests elegidos, `--parte` se ignora: el identificador decide la herramienta | Claude, por delegación | 2026-12-30 | 2 |
| Una medida de cobertura sin datos vale 0 % y falla | Claude, por delegación | 2026-12-30 | 2 |
| Se rechaza también `@archivo`, que Pytest lee como lista de opciones (la spec solo nombraba `-`) | Claude, por delegación | 2026-12-30 | 2 |
| Cada suite se corta a los 480 segundos y muestra su salida parcial (no estaba en la spec) | Claude, por delegación | 2026-12-30 | 2 |
| Si se corta solo el comando principal o vence el límite, algún proceso hijo puede seguir corriendo; se acepta | Claude, por delegación | 2026-12-30 | 2 |
| `tests/test_ci.py` compara el workflow completo con el esperado; cambiar el CI obliga a cambiar el test | Claude, por delegación | 2026-12-30 | 3 |
| El test no comprueba que un SHA sea el de su versión: se confirmó contra GitHub y se ve en el diff | Claude, por delegación | 2026-12-30 | 3 |
| `package-manager-cache: false` es preventivo: hoy la caché no se activaría con este `package.json` | Claude, por delegación | 2026-12-30 | 3 |
| En el check Estilo, si falla Ruff no corre Oxlint | Claude, por delegación | 2026-12-30 | 3 |

## Evidencia del rojo en Block 2

Los diez tests de la spec fallaron porque el módulo no existía. Después del recibo rojo cambió el
ejecutor falso de `tests/test_pruebas.py` y, tras las revisiones, se sumaron casos y dos tests:
`test_proceso_que_no_inicia_es_error` y `test_suite_colgada_termina_con_error`. Los que cubren código
nuevo se vieron fallar antes de escribirlo. Los que refuerzan código ya correcto se comprobaron
alterándolo en una copia.

## Evidencia del rojo en Block 3

Los seis tests fallaron porque faltaba el workflow. Después de las revisiones se reescribió su
comparación, que dejaba pasar 31 de 36 alteraciones del verificador; las más graves quedaron como casos.
