# Verification FEAT-004

| Field | Value |
|---|---|
| Module | app/bandeja.py, app/main.py, frontend/src/api.ts, frontend/src/bandeja.ts, frontend/src/componentes/ListaOperaciones.tsx, frontend/src/estilos.css |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | Ruff, Oxlint y `tsc`: limpio |

Verificación hecha por agentes de IA que no escribieron el código, cada vez en un clon nuevo con las
dependencias de los lockfiles. No es una revisión humana.

| Ronda | Fecha | Commit | Alcance |
|---|---|---|---|
| 1 | 2026-12-30 | `6a9185c` | Bloques 1 y 2 |
| 2 | 2026-12-30 | `54552fe` | Bloque 3, las correcciones de la review |
| 3 | 2026-12-31 | `b33180b` | Los cuatro bloques y los 14 criterios, incluido el test `f0116a0`, que no tenía revisión independiente |
| 4 | 2027-01-01 | `355dd1e` | Los cuatro bloques y los 14 criterios. Desde la tercera solo cambiaron documentos y registros de DAW |

Los números son de la cuarta ronda, iguales a los de la tercera.

| Suite | Pasan | Omitidos | Líneas | Ramas | Funciones |
|---|---|---|---|---|---|
| Python, `app/` y `scripts/` | 256 de 256 | 0 | 344 de 344 | 80 de 80 | 32 de 32 |
| Pantalla, `frontend/src/` | 46 de 46 | 0 | 149 de 149 | 159 de 159 | 66 de 66 |

La pantalla pasa también en orden aleatorio y, en la primera ronda, con otras dos zonas horarias.

## Acceptance criteria
- ✅ AC-01 — `test_lista_operaciones_con_estado`, `test_muestra_lista_con_estados` (app/bandeja.py, `resumir`)
- ✅ AC-02 — `test_resumen_con_codigos_distintos`, `test_resumen_no_repite_codigos`, `test_resumen_sin_codigos`, `test_varios_codigos_o_ninguno`
- ✅ AC-03 — `test_filtra_por_estado` (frontend/src/bandeja.ts, `prepararBandeja`)
- ✅ AC-04 — `test_filtra_por_codigo`
- ✅ AC-05 — `test_filtros_sin_resultados_y_quitarlos` (ListaOperaciones.tsx, `quitarFiltros`)
- ✅ AC-06 — `test_ordena_como_instantes`, `test_cambia_el_orden`, `test_ordena_por_inicio` (frontend/src/bandeja.ts, `comparar`)
- ✅ AC-07 — `test_empate_se_ordena_por_id`, `test_ordena_por_inicio`, `test_muestra_lista_con_estados`
- ✅ AC-08 — `test_buscar_una_operacion_filtrada`
- ✅ AC-09 — `test_volver_conserva_filtros_y_orden`
- ✅ AC-10 — `test_responde_en_dos_segundos_p95`, con 100 pedidos a la lista
- ✅ AC-11 — `test_rotulo_datos_simulados`; los datos simulados no cambian
- ✅ AC-12 — `test_rotulos_del_inicio_y_de_los_codigos`, `test_sin_encabezados_se_ven_los_rotulos` (ListaOperaciones.tsx y estilos.css), y en un navegador en 11 anchos
- ✅ AC-13 — `test_lista_con_formato_invalido_muestra_error`, con 25 casos (frontend/src/api.ts, `listarOperaciones`), y en un navegador
- ✅ AC-14 — `test_valores_desconocidos_no_son_un_error` (frontend/src/api.ts, `esResumenOperacion`)

## Spec blocks
- ✅ Block 1 — archivos y lógica completos, 6 de 6 tests
- ✅ Block 2 — archivos y lógica completos, 15 de 15 tests y uno adicional
- ✅ Block 3 — archivos y lógica completos, 4 de 4 tests y uno adicional
- ✅ Block 4 — archivos y lógica completos, 2 de 2 tests; rojo reproducido con el `api.ts` anterior

## Tests

Todos existen y pasan. Además de los nombrados en los criterios:
- ✅ `test_resumen_con_evento_faltante`
- ✅ `test_ordena_por_id`
- ✅ `test_operacion_sin_fecha_va_al_final`
- ✅ `test_opciones_salen_de_los_datos`
- ✅ `test_error_al_cargar_la_lista`
- ✅ `test_lista_vacia_no_culpa_a_los_filtros`, adicional
- ✅ `test_vista_unica_solo_debajo_de_1100_px` y `test_texto_de_14_px_o_mas`, las dos reglas de FEAT-002
- ✅ Sad-path tests: evento faltante, operación sin fecha, lista vacía, filtros sin resultados, lista que no carga, lista con formato inválido y cuerpo que no es JSON

## Unión entre el servidor y la pantalla

- La respuesta real de la API es idéntica a los datos que usan los tests de la pantalla, y cumple sus tipos.
- La validación de la pantalla acepta la respuesta real y la rechaza si a una sola operación le falta un campo.
- Diez alteraciones que cruzan las dos partes, las diez detectadas.
- Diecisiete alteraciones de la validación: 13 detectadas; las otras 4 no cambian el resultado.

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — lógica de negocio al 100 %
- ✅ W-VER-03 — sin tests que dependan del orden ni de la zona horaria

## Observaciones no bloqueantes

| ID | Severidad | Observación |
|---|---|---|
| H-1 | Baja | Los valores de la respuesta están copiados en `frontend/src/App.test.tsx` y `tests/test_api.py`, y ningún test los compara. Hoy coinciden. Está en `docs/mejoras-futuras.md` |
| H-2 | Baja | En las filas apiladas, un lector de pantalla puede anunciar dos veces el rótulo. No se probó con uno real. Decisión registrada en `docs/daw/specs/decisions-FEAT-004.md` |
| H-3 | Baja | Cuatro esperas fijas de 20 ms en `frontend/src/App.test.tsx`, anteriores a las correcciones: en un equipo lento podrían no detectar una regresión |
| H-4 | Baja | `test_sin_encabezados_se_ven_los_rotulos` lee el texto de la hoja de estilos, no el resultado visual: no detectó tres alteraciones. Es la mejora A7 de `docs/mejoras-futuras.md` |
| H-5 | Baja | DAW no pudo medir la cobertura de `main` y no la comparó. El total es 100 % |
| H-6 | Informativa | Un estado llamado `constructor` mostraría un ícono vacío. La API no puede emitirlo |

- En la segunda ronda, el verificador comprobó la pantalla en un navegador, de 1920 a 320 px: lista y
  operación juntas desde 1100 px, sin desborde ni texto menor a 14 px.
- En la tercera, lo comprobó en Chrome a 1440, 1200 y 500 px: con datos reales la lista es correcta, y una respuesta
  sin `codigos_motivo` muestra el error, sin tabla ni filtros y con el buscador a la vista.
- Los rótulos de las filas apiladas no tenían un test. Se volvió a CODE para agregarlo.
- Los recibos guardan que cada test empezó en rojo, pero no qué aserción se rompió.
- En la primera ronda, los reportes del cierre de CODE se commitearon ya en VERIFY (`9184323`), porque un hook detuvo el
  primer intento. No cambiaron entre un momento y otro.

## Cuarta ronda

**Motivo:** el commit `355dd1e` registró A9 en `docs/mejoras-futuras.md`, un archivo del Block 4, y los cuatro
recibos verdes quedaron vencidos. Carina autorizó volver de CLOSEOUT a VERIFY. No cambió código ni tests.

- Los recibos verdes de los bloques 1 a 4 se renovaron con `daw.py test green`. DAW midió 63 de 63 líneas cambiadas.
- El rojo del Block 4 se reprodujo otra vez. El de los bloques 1 a 3 se leyó en sus recibos.
- Veinte alteraciones nuevas: 19 detectadas; la otra no cambia el resultado.
- En esta ronda no se miró la pantalla en un navegador. Los estilos y los componentes no cambian desde la segunda.
- Las afirmaciones sobre A9 se contrastaron con el código de DAW. Dos precisiones para cuando se abra su ticket:

| ID | Severidad | Observación |
|---|---|---|
| V4-1 | Baja | DAW busca `verifier:` y `arch:` en cualquier parte del archivo, no como líneas: el control es más débil que lo descrito |
| V4-2 | Baja | El criterio de cierre de A9 debe cubrir también el `context-check.md` sin ticket |

Quedan acá y no en `docs/mejoras-futuras.md`, porque editarlo volvería a vencer los recibos.

**Fallas de `daw verify` en `1d80421`:** 44, ninguna de una evidencia vigente.

| Cantidad | Clase |
|---|---|
| 34 | Históricas: 17 recibos de vueltas anteriores, cada uno marcado dos veces, por corresponder a otra versión del documento y por haberlo anulado un regreso |
| 10 | Del propio comando: no reconoce los recibos `test-*.json`, que la regla F-VER-07 sí lee |

Los recibos anteriores se conservan, así que el comando sigue terminando en `FAILED`.

Result: PASSED
