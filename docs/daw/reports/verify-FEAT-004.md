# Verification FEAT-004

| Field | Value |
|---|---|
| Module | app/bandeja.py, app/main.py, frontend/src/bandeja.ts, frontend/src/componentes/ListaOperaciones.tsx |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | Ruff, Oxlint y `tsc`: limpio |

Verificación hecha el 2026-12-30 sobre el commit `6a9185c` por un agente que no escribió el código, en
un clon nuevo con las dependencias de los lockfiles.

| Suite | Pasan | Omitidos | Líneas | Ramas | Funciones |
|---|---|---|---|---|---|
| Python, `app/` y `scripts/` | 256 de 256 | 0 | 344 de 344 | 80 de 80 | 32 de 32 |
| Pantalla, `frontend/src/` | 39 de 39 | 0 | 140 de 140 | 140 de 140 | 63 de 63 |

La pantalla pasa también en orden aleatorio y con otras dos zonas horarias.

## Acceptance criteria
- ✅ AC-01 — `test_lista_operaciones_con_estado`, `test_muestra_lista_con_estados` (app/bandeja.py, `resumir`)
- ✅ AC-02 — `test_resumen_con_codigos_distintos`, `test_resumen_no_repite_codigos`, `test_resumen_sin_codigos`, `test_varios_codigos_o_ninguno`
- ✅ AC-03 — `test_filtra_por_estado` (frontend/src/bandeja.ts, `prepararBandeja`)
- ✅ AC-04 — `test_filtra_por_codigo`
- ✅ AC-05 — `test_filtros_sin_resultados_y_quitarlos` (ListaOperaciones.tsx, `quitarFiltros`)
- ✅ AC-06 — `test_ordena_como_instantes`, `test_cambia_el_orden` (frontend/src/bandeja.ts, `comparar`)
- ✅ AC-07 — `test_empate_se_ordena_por_id`, `test_muestra_lista_con_estados`
- ✅ AC-08 — `test_buscar_una_operacion_filtrada`
- ✅ AC-09 — `test_volver_conserva_filtros_y_orden`
- ✅ AC-10 — `test_responde_en_dos_segundos_p95`, con 100 pedidos a la lista
- ✅ AC-11 — `test_rotulo_datos_simulados`; los datos simulados no cambian

## Spec blocks
- ✅ Block 1 — archivos y lógica completos, 6 de 6 tests
- ✅ Block 2 — archivos y lógica completos, 15 de 15 tests y uno adicional

## Tests

Todos existen y pasan. Además de los nombrados en los criterios:
- ✅ `test_resumen_con_evento_faltante`
- ✅ `test_ordena_por_id`
- ✅ `test_operacion_sin_fecha_va_al_final`
- ✅ `test_opciones_salen_de_los_datos`
- ✅ `test_error_al_cargar_la_lista`
- ✅ `test_lista_vacia_no_culpa_a_los_filtros`, adicional
- ✅ Sad-path tests: evento faltante, operación sin fecha, lista vacía, filtros sin resultados y lista que no carga

## Unión entre el servidor y la pantalla

- La respuesta real de la API es idéntica a los datos que usan los tests de la pantalla, y cumple sus tipos.
- Diez alteraciones que cruzan las dos partes, las diez detectadas.

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — lógica de negocio al 100 %
- ✅ W-VER-03 — sin tests que dependan del orden ni de la zona horaria

## Observaciones no bloqueantes

| ID | Severidad | Observación |
|---|---|---|
| H-1 | Baja | Los valores de la respuesta están copiados en `frontend/src/App.test.tsx` y `tests/test_api.py`, y ningún test los compara. Hoy coinciden. Queda para otro ticket |

- El aspecto en un navegador lo comprobó Claude durante CODE; el agente verificador no lo repitió.
- Los recibos guardan que cada test empezó en rojo, pero no qué aserción se rompió.
- Los reportes del cierre de CODE se commitearon ya en VERIFY (`9184323`), porque un hook detuvo el
  primer intento. No cambiaron entre un momento y otro.

Result: PASSED
