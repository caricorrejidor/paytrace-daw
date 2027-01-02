# Mejoras futuras

Pendientes que no entraron en su ticket. Ninguno tiene fecha asignada.

## Prioritario

| Origen | Corrección | Estado | Decidió |
|---|---|---|---|
| FEAT-004, [A2](https://github.com/caricorrejidor/paytrace-daw/pull/7#discussion_r5113759643) | Garantizar que `scripts/pruebas.py` ejecute solo los tests pedidos, por archivo y nombre | FIX independiente, sin ticket abierto todavía | Carina |
| FEAT-004, A9 | Aislar las evidencias de DAW por ticket y por bloque, para que no acepte las que quedaron de un ticket anterior | Mejora prioritaria, sin ticket abierto todavía | Carina |

**A2 en detalle**
- **Causa:** `correr_elegidos` pide a Vitest todos los archivos y todos los nombres juntos. Si se piden
  `A::test_a` y `B::test_b`, también corre `A::test_b` o `B::test_a` cuando existen. El patrón tampoco fija
  el comienzo del nombre, así que incluye los tests cuyo nombre termina igual.
- **Consecuencia:** un test ajeno que falla podría hacer pasar por buena una evidencia en rojo.
- **Alcance:** solo los tests de la pantalla. Pytest recibe cada test por su identificador exacto.
- **Hoy no ocurre:** ningún nombre de test de la pantalla se repite ni es el final de otro.
- **Criterio de cierre:** un test de regresión con nombres coincidentes en dos archivos, que falle antes de
  la corrección.

**A9 en detalle**
- **Qué pasó:** al empezar FEAT-004, DAW aceptó el bloque 1 como terminado con las revisiones de FEAT-003. Está
  en los incidentes de `docs/daw/specs/decisions-FEAT-004.md`. Las revisiones del bloque se hicieron después y
  son propias de FEAT-004.
- **Causa:** las revisiones se guardan en `.daw-work/review-block-N.md`, sin el ticket en el nombre, y esa
  carpeta no se vacía entre tickets. `block_review_missing` (`.daw/scripts/validate-transition.py`) solo
  comprueba que el archivo tenga las líneas `verifier:` y `arch:`.
- **Comprobado el 2027-01-01 en una carpeta temporal:** acepta una revisión con fecha de 1970 y también una
  con los dos veredictos en `FAIL`. Lo mismo pasa al salir de CLASSIFY con un `context-check.md` sin ticket.
- **Entre bloques:** el número separa un bloque de otro, pero si un bloque se rehace, sirve su revisión vieja.
- **Dónde corregirlo:** en DAW. PayTrace no define ese control y el proceso no permite editar `.daw/`. El
  propio DAW ya descarta por fecha las revisiones viejas al contar rondas (`.daw/scripts/daw_park.py`), pero no
  en este control. No se comprobó si una versión posterior a la 0.57.1 ya lo resuelve.
- **Mientras tanto, en PayTrace:** antes de empezar un ticket, apartar de `.daw-work/` las evidencias del
  anterior. Reduce el riesgo, pero depende de acordarse.
- **Criterio de cierre:** DAW rechaza una revisión de otro ticket, una anterior a la última versión del bloque
  y una con un veredicto en `FAIL`, con un test para cada caso.

## Sin prioridad asignada

| Origen | Mejora | Por qué se postergó | Decidió |
|---|---|---|---|
| FEAT-003, H-1 | Que el CI detecte si el script `test` de `frontend/package.json` deja de ejecutar los tests: hoy el check quedaría en verde sin probar nada. El mismo hallazgo abarca el script `build`, los mínimos de `frontend/vite.config.ts` y `--cov=app` de `pyproject.toml`. Ver `docs/daw/reports/verify-FEAT-003.md` | No bloqueaba FEAT-003 y el cambio se ve en el diff. Quedó para un ticket posterior | Claude, por delegación. Carina confirmó registrarla acá |
| FEAT-004, H2 | Mostrar la zona horaria del inicio. Con zonas distintas, el orden es correcto pero parece equivocado | "El ordenamiento es correcto y los datos actuales utilizan el mismo huso horario" | Carina |
| FEAT-004, H4 | Filtrar las operaciones sin código de motivo, como OP-0004 | "Es una mejora funcional válida, pero excede los requisitos actuales" | Carina |
| FEAT-004, verificación | Un solo JSON con la respuesta esperada de la API para los tests de las dos partes, hoy copiada en cada una | Es ajeno a la bandeja | Claude, por delegación |
| FEAT-004, verificación | Reemplazar cuatro esperas fijas de 20 ms en `frontend/src/App.test.tsx` | Son anteriores a las correcciones y no producen fallas | Claude, por delegación |
| FEAT-004, [A3](https://github.com/caricorrejidor/paytrace-daw/pull/7#discussion_r5106047015) | Garantizar el orden cronológico del trace desde el dominio. Hoy lo ordena la carga del JSON (`app/almacenamiento.py`) y `resumir` confía en ese orden | Retomar al incorporar otra fuente de datos | Carina |
| FEAT-004, [A4](https://github.com/caricorrejidor/paytrace-daw/pull/7#discussion_r5106047017) | Definir la precisión temporal entre la API y la pantalla. Ver "Limitación de precisión temporal" | Resolver al incorporar fracciones de segundo | Carina |
| FEAT-004, [A5](https://github.com/caricorrejidor/paytrace-daw/pull/7#discussion_r5109909600) | Generar los tipos de la pantalla desde OpenAPI, en lugar de `string` para estados, eventos y códigos. Hoy el compilador tampoco avisa si la comprobación de `frontend/src/api.ts` olvida un campo nuevo | Corresponde a un ticket específico | Carina |
| FEAT-004, [A6](https://github.com/caricorrejidor/paytrace-daw/pull/7#discussion_r5109909611) | Tests de contrato entre la respuesta de FastAPI y los tipos que usa React | Corresponde a un ticket específico, junto con A5 | Carina |
| FEAT-004, A7 | Pruebas E2E con Playwright: visibilidad, anchos de pantalla y navegación. Los tests de `estilos.css` leen el texto de la hoja y no ven la pantalla | Registrada como mejora futura | Carina |
| FEAT-004, A8 | Garantizar que `ResultadoDiagnostico` tenga exactamente uno de sus dos campos, `diagnostico` o `aviso`. Hoy lo dice su documentación, pero nada lo impide | Resolver al implementar AC01 o AB05 | Carina |
| FEAT-004, A1 | Comprobar también el formato de las respuestas de `/api/operacion` y `/api/diagnostico` | A1 se limitó a `/api/operaciones`. Conviene evaluarlo con A5 y A6 | Claude, por delegación |
| FEAT-005, spec | Corregir en DAW el falso positivo de F-SPEC-08: marcó un cuadro documental de la spec como si fuera una base de datos | Se reescribió la frase y la spec pasó, sin modificar los controles de DAW | Carina |
| FEAT-005, Gitleaks | Gestionar las huellas legítimas de los recibos de DAW sin debilitar Gitleaks. Hoy cada versión nueva de `frontend/src/api.ts` pide sumar su huella en `.gitleaks.toml` | La excepción se limitó a las tres huellas conocidas, en sus rutas | Carina |
| FEAT-005, Dependabot | Agrupar las versiones mayores de CodeQL. Hoy `init` y `analyze` llegarían en dos Pull Requests, que hay que unir a mano | Las versiones menores y de corrección ya van agrupadas. Cambiarlo exigía modificar la spec aprobada | Claude, por delegación |
| FEAT-005, seguridad | Ocultar en DAW cualquier credencial. Hoy solo oculta `DAW_GITHUB_TOKEN` y `DAW_AZURE_TOKEN`: otro secreto escrito en un título, un motivo o una revisión quedaría en sus registros. Ver `docs/daw/security/sast-FEAT-005.md` | Riesgo medio, sin corregir. No se encontró ningún caso y el proceso no permite modificar `.daw/`. Mientras tanto, Push Protection y Gitleaks pueden detectar los formatos que conocen | Carina |

A7 y A8 vienen de la [tercera revisión técnica](https://github.com/caricorrejidor/paytrace-daw/pull/7#pullrequestreview-6580075193) del Pull Request #7.

## Limitación de precisión temporal

La API admite hasta microsegundos, pero la pantalla ordena con `Date.parse`, que llega a milisegundos.
Dos inicios que difieren en menos de un milisegundo pueden quedar como iguales, y entonces decide el ID.

Los datos simulados no tienen fracciones de segundo, así que hoy no afecta el orden. La fecha que se
muestra tampoco cambia, porque llega hasta los minutos.
