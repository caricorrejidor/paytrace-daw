# Verification FEAT-003

| Field | Value |
|---|---|
| Module | .github/workflows/ci.yml, scripts/pruebas.py, tests/, configuración de linters |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | Ruff, Oxlint y `tsc`: limpio |

Verificación hecha el 2026-12-30 sobre el commit `bdc6e5c` por un agente que no escribió el código, en
clones nuevos con las dependencias de los lockfiles.

| Suite | Pasan | Omitidos | Líneas | Ramas | Funciones |
|---|---|---|---|---|---|
| Python, `app/` y `scripts/` | 251 de 251 | 0 | 327 de 327 | 78 de 78 | 31 de 31 |
| Pantalla, `frontend/src/` | 26 de 26 | 0 | 107 de 107 | 107 de 107 | 44 de 44 |

Las dos suites también pasan en otro orden de ejecución.

## Acceptance criteria
- ✅ AC-01 — `test_checks_con_nombre_fijo` (.github/workflows/ci.yml, los cinco jobs)
- ✅ AC-02 — `test_suite_fallida_termina_con_error` (scripts/pruebas.py, `correr`); se rompió un test real de cada parte y el registro lo nombró
- ✅ AC-03 — `test_cobertura_insuficiente_rechazada`, `test_estilo_invalido_rechazado`, `test_comando_de_pantalla_faltante`; se comprobó con defectos reales de cobertura, estilo, tipos y compilación
- ✅ AC-04 — `test_reporte_conjunto_con_ambas_partes` (scripts/pruebas.py, `correr_partes`)
- ✅ AC-05 — `test_instalacion_sin_lockfile_rechazada`, `test_lockfile_invalido_rechazado`; con dependencias alteradas, las dos instalaciones se detienen y npm instala 0 paquetes
- ✅ AC-06 — `test_limite_de_tiempo_faltante` (`timeout-minutes: 10` en los cinco jobs)
- ✅ AC-07 — `test_permiso_o_secreto_no_autorizado`, `test_accion_sin_version_fija_rechazada`; los tres SHA coinciden con sus etiquetas oficiales

## Pendiente de observar en GitHub

El Pull Request se abre en CLOSEOUT, así que ninguna corrida real existe todavía. Falta ver los cinco
checks en el Pull Request, su resultado rojo ante un test roto de cada parte, su vuelta a verde, y
registrar sus nombres exactos. El corte a los 10 minutos lo aplica GitHub y no se provocó.

## Spec blocks
- ✅ Block 1 — archivos y lógica completos, 3 de 3 tests
- ✅ Block 2 — archivos y lógica completos, 10 de 10 tests y dos adicionales
- ✅ Block 3 — archivos y lógica completos, 6 de 6 tests; las corridas en GitHub quedan para CLOSEOUT

## Tests

Todos existen y pasan. Además de los nombrados en los criterios:
- ✅ `test_framework_excluido_del_estilo`
- ✅ `test_reparto_de_tests_elegidos`
- ✅ `test_dependencias_de_pantalla_faltantes`
- ✅ `test_reporte_faltante_es_error`
- ✅ `test_identificador_invalido_rechazado`
- ✅ `test_elegido_inexistente_es_error`
- ✅ `test_lcov_con_funciones_compatibles`
- ✅ `test_ejecutar_procesos_reales`
- ✅ `test_proceso_que_no_inicia_es_error`
- ✅ `test_suite_colgada_termina_con_error`
- ✅ Sad-path tests: identificadores inválidos, reportes y dependencias faltantes, procesos que no inician o se cuelgan

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — lógica de negocio al 100 %
- ✅ W-VER-03 — sin tests que dependan del orden

## Hallazgos no bloqueantes

| ID | Severidad | Hallazgo |
|---|---|---|
| H-1 | Media | Ningún test fija los scripts `test` y `build` de `frontend/package.json`, los mínimos de `frontend/vite.config.ts` ni `--cov=app` en `pyproject.toml`. Cambiarlos debilitaría un check sin ponerlo en rojo; el cambio se ve en el diff |
| H-2 | Baja | `tests/test_ci.py` solo mira `ci.yml`: no detectaría otro workflow con más permisos |
| H-3 | Baja | De 75 alteraciones dirigidas al workflow se detectaron 69. De las otras seis, cuatro solo cambian un comentario, una hace que el comando termine mal y una cambia un SHA por otro |
| H-4 | Baja | R-04 del modelo de amenazas no menciona H-1 ni H-2 |

H-1 y H-2 quedan para un ticket posterior.

Result: PASSED
