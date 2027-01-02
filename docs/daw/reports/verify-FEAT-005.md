# Verification FEAT-005

| Field | Value |
|---|---|
| Module | .github/workflows/seguridad.yml, .github/dependabot.yml, .gitleaks.toml, configuración de GitHub y documentación |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | Ruff, Oxlint, `tsc` y la compilación: limpio |

Verificación hecha el 2027-01-02 sobre el commit `9c2b48e` por un agente que no escribió el código ni participó en las
revisiones de los bloques. Corrió 174 tests y los tres pasos del check Secretos, y consultó la API de GitHub en modo lectura.
La suite completa la corrió DAW: 373 tests de Python y 46 de la pantalla.

## Acceptance criteria
- ✅ AC-01 — `test_evidencia_de_bloqueo_faltante_rechazada`; la API informa activos Secret Scanning y Push Protection
- ✅ AC-02 — `test_evidencia_de_bloqueo_faltante_rechazada`; GitHub rechazó el token ficticio y la rama no existe
- ✅ AC-03 — `test_check_de_seguridad_faltante`, `test_excepcion_de_gitleaks_amplia_rechazada` (.github/workflows/seguridad.yml, .gitleaks.toml); 214 commits sin hallazgos en el equipo; el check en GitHub, pendiente de observar
- ✅ AC-04 — `test_busqueda_de_secretos_recortada_rechazada`; los nueve casos de la autoprueba dieron lo esperado, también un token dentro de un recibo de DAW
- ✅ AC-05 — `test_check_de_seguridad_faltante`, `test_codigo_excluido_de_codeql_rechazado`; ninguna carpeta excluida; la publicación de resultados, pendiente de observar
- ✅ AC-06 — `test_ecosistema_de_dependabot_faltante`, `test_revision_de_dependabot_no_semanal_rechazada`; avisos y correcciones activos; los tres ecosistemas se observan después del merge
- ✅ AC-07 — `test_check_obligatorio_faltante_en_el_readme` comprueba los ocho nombres; la regla de `main` cambia en CLOSEOUT y el bloqueo está pendiente de observar
- ✅ AC-08 — `test_seccion_l13_incompleta_rechazada`, `test_tag_publicado_sin_release_rechazado`
- ✅ AC-09 — `test_accion_de_seguridad_sin_sha_rechazada`, `test_permiso_de_seguridad_no_autorizado`, `test_gitleaks_sin_huella_comprobada_rechazado`
- ✅ AC-10 — `ci.yml` y `tests/test_ci.py` sin cambios; cobertura del 100 %; los cinco checks en GitHub, pendientes de observar

## Pendiente de observar en GitHub

El ✅ de AC-03, AC-05, AC-06, AC-07 y AC-10 abarca lo que se puede comprobar antes del Pull Request. Falta:

| Qué | Cuándo |
|---|---|
| Los ocho checks en verde | Al abrir el Pull Request |
| Las alertas de CodeQL publicadas, y su relación con las 12 ya analizadas | Al abrir el Pull Request |
| La regla de `main` con ocho checks y el bloqueo por alertas altas o críticas | En CLOSEOUT |
| Los tres ecosistemas de Dependabot | Después del merge |

El resultado se registra en un comentario del Pull Request.

## Spec blocks
- ✅ Block 1 — archivos y lógica completos, 7 de 7 tests
- ✅ Block 2 — archivos y lógica completos, 2 de 2 tests; la vista de GitHub queda para después del merge
- ✅ Block 3 — configuración, prueba de bloqueo y documentos completos, 4 de 4 tests y uno adicional

## Tests
- ✅ Sad-path tests: los 13 tests de la spec alteran una copia y exigen que se rechace
- ✅ `test_cita_de_carina_invalida_rechazada` — adicional, no está en la spec

La autoprueba de Gitleaks tiene un caso más que la spec: un archivo marcado como binario. Está en las decisiones.

## Amenazas
- ✅ R-01, R-03, R-04, R-05 y R-07 — mitigaciones implementadas
- R-02 y R-06 — en parte: falta exigir los controles nuevos en `main`, en CLOSEOUT
- R-08 — la configuración anterior está guardada y la regla de `main` todavía no se tocó

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — lógica de negocio al 100 %, sin cambios en este ticket
- ✅ W-VER-03 — sin tests que dependan del orden; comparan archivos completos a propósito

## Alertas de CodeQL

La corrida local dio 0 en PayTrace y 12 altas en scripts de DAW. Un agente de seguridad independiente las clasificó como falsas.
Carina todavía no decidió su descarte y no se descartó ninguna.

## Hallazgos no bloqueantes

| ID | Severidad | Hallazgo | Qué se hizo |
|---|---|---|---|
| H-1 | Baja | Un workflow nuevo, fuera de los dos conocidos, no lo controla ningún test. GitHub sí le exigiría acciones fijadas por SHA | Se informa a Carina. La spec no lo pide |
| H-2 | Baja | DAW no pudo medir la cobertura de `main`, así que no hay comparación. El ticket no agrega líneas medibles | Queda dicho acá |
| H-3 | Baja | Los recibos de los bloques 1 y 2 vencieron con el bloque 3 | Se renovaron y los commitea DAW |
| H-4 | Baja | Los registros de DAW publican datos del equipo, como una ruta y su nombre. No son credenciales y pasa desde tickets anteriores | Se informa a Carina. No se modifica DAW |
| H-5 | Baja | El ocultamiento limitado de DAW no está en `docs/mejoras-futuras.md`, aunque sí en L13 y en el análisis de seguridad | Se informa a Carina |

Result: PASSED
