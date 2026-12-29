# Verification FEAT-002

| Field | Value |
|---|---|
| Module | app/almacenamiento.py, app/dominio.py, app/diagnostico.py, app/main.py, frontend/src/ |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | `tsc --noEmit` en `frontend/`: limpio. En Python no aplica: AGENTS.md declara Ruff como "por incorporar" |

Verificación hecha el 2026-12-29 sobre el commit `40bbf4f` por dos agentes que no escribieron el
código, cada uno en un clon nuevo. Uno revisó el código, la spec y los tests. El otro usó la
aplicación real en Chrome, sin API simulada.

| Suite | Pasan | Omitidos | Líneas | Ramas | Funciones |
|---|---|---|---|---|---|
| `uv run pytest` | 146 de 146 | 0 | 201 de 201 | 42 de 42 | 18 de 18 |
| `npm --prefix frontend test` | 26 de 26 | 0 | 107 de 107 | 107 de 107 | 44 de 44 |

Las dos suites también pasan con otro orden de ejecución.

## Acceptance criteria
- ✅ AC-01 — `test_carga_las_cinco_operaciones`, `test_lista_operaciones_con_estado`, `test_muestra_lista_con_estados` (app/main.py, `listar_operaciones`)
- ✅ AC-02 — `test_operacion_existente_sin_diagnostico`, `test_consulta_por_busqueda_y_por_lista` (app/main.py, `consultar_operacion`)
- ✅ AC-03 — `test_operacion_no_encontrada_404`, `test_no_encontrada_muestra_mensaje` (app/main.py, `buscar_operacion`)
- ✅ AC-04 — `test_id_invalido_422`, `test_id_invalido_o_vacio_muestra_mensaje` (app/main.py, `buscar_operacion`)
- ✅ AC-05 — `test_trace_ordenado_por_momento`, `test_eventos_con_hora_y_emisor`, `test_trace_en_orden_con_datos`, `test_trace_muestra_eventos_y_datos` (app/almacenamiento.py y frontend/src/componentes/Trace.tsx)
- ✅ AC-06 — `test_diagnostico_igual_al_motor`, `test_diagnostico_muestra_cuatro_campos` (app/diagnostico.py, `resolver_pedido`)
- ✅ AC-07 — `test_senala_solo_los_eventos_citados` (frontend/src/componentes/Trace.tsx)
- ✅ AC-08 — `test_operacion_ok_recibe_aviso`, `test_aviso_operacion_ok` (app/diagnostico.py, `resolver_pedido`)
- ✅ AC-09 — `test_caso_no_cubierto_recibe_aviso`, `test_aviso_caso_no_cubierto` (app/diagnostico.py, `resolver_pedido`)
- ✅ AC-10 — `test_arranque_en_copia_nueva`, comprobación manual: clon nuevo y solo `npm --prefix frontend start`; respondió 200 en 12,6 s, con paquetes en caché
- ✅ AC-11 — `test_responde_en_dos_segundos_p95`; por HTTP, 100 pedidos de cada tipo: p95 de 4,0 ms el trace y 4,1 ms el diagnóstico
- ✅ AC-12 — `test_carga_las_cinco_operaciones`, `test_encabezados_impiden_conexiones_externas`, `test_rotulo_datos_simulados`; en Chrome, 0 conexiones externas

Los requisitos FR-01 a FR-06 y NFR-01 a NFR-03 quedan cubiertos por esos criterios.

## Integración de React, FastAPI y el motor

Los valores esperados se escribieron a mano desde `PRD.md` y el change. En las cinco operaciones
coinciden con lo que da el motor, lo que responde la API y lo que muestra la pantalla.

| Operación | Causa o aviso | Eventos citados | Evidencia de la recomendación | Coinciden |
|---|---|---|---|---|
| OP-0001 | fondos insuficientes | EV-0102 | vacía | ✅ |
| OP-0002 | aviso: la operación no tiene un fallo para investigar | sin campo | sin campo | ✅ |
| OP-0003 | no concluyente | EV-0302, EV-0303 | vacía | ✅ |
| OP-0004 | no concluyente | vacío | vacía | ✅ |
| OP-0005 | aviso: caso no cubierto | sin campo | sin campo | ✅ |

Los tests de la pantalla simulan la API. Sus respuestas simuladas coinciden con las reales en las 21
direcciones comparadas, y los 26 casos también pasan con respuestas grabadas de la API real.

En Chrome, en ocho anchos de 320 a 1920 px: sin desplazamiento horizontal, sin bloqueos de la CSP y
amarillo solo en la evidencia citada. También se comprobaron el teclado, el foco, "Volver a
operaciones" y la recuperación después de un corte de conexión.

## Spec blocks
- ✅ Block 1 — archivos y lógica completos, 7 de 7 tests
- ✅ Block 2 — archivos y lógica completos, 11 de 11 tests
- ✅ Block 3 — archivos y lógica completos, 18 de 18 tests automáticos y la comprobación manual; la usuaria aprobó el aspecto

La sección "Final verification" de la spec se cumple completa. `diagnosticar`, los tests de FEAT-001
y sus registros no cambiaron.

## Tests

Todos existen y pasan. Además de los nombrados en los criterios:
- ✅ `test_archivo_faltante_o_mal_formado_rechazado`
- ✅ `test_campo_faltante_rechazado`
- ✅ `test_valor_invalido_rechazado`
- ✅ `test_id_duplicado_rechazado`
- ✅ `test_sirve_la_pantalla_compilada`
- ✅ `test_error_de_conexion_muestra_mensaje`
- ✅ `test_descarta_respuesta_vieja`
- ✅ `test_error_en_diagnostico_conserva_el_trace`
- ✅ `test_recorrido_por_emisor`
- ✅ `test_enlaces_a_la_evidencia`
- ✅ `test_volver_a_operaciones`
- ✅ `test_foco_en_cada_paso`
- ✅ `test_estado_pendiente_no_parece_falla`
- ✅ Sad-path tests: cubren la carga de datos, las dos rutas que reciben un ID y la pantalla

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — lógica de negocio al 100 %
- ✅ W-VER-03 — sin tests que dependan del orden

## Hallazgos no bloqueantes

De 30 cambios deliberados al código, los tests detectaron 20. En los otros 10 el código actual es
correcto, pero ningún test automático avisaría si cambiara (H-1 a H-3).

| ID | Severidad | Hallazgo |
|---|---|---|
| H-1 | Media | Ningún test edita el buscador antes de pedir el diagnóstico. Hoy se usa la operación abierta (frontend/src/App.tsx:125) |
| H-2 | Media | Ningún test fija que el servidor escuche solo en 127.0.0.1 (frontend/package.json:10), la mitigación de R-01 |
| H-3 | Baja | Sin test: ruta a `frontend/dist`, respuesta 500 con JSON válido, ícono y color de OK, sentido y ancho de los tramos del recorrido, `flushSync`, `preventScroll` y la hora exacta de OP-0003 |
| H-4 | Baja | Siguen sin test los íconos de rechazo y reversa, el tope de altura entre eventos y el descarte de un pedido al volver |
| H-5 | Baja | Desde Chrome de Windows hubo demoras aisladas de hasta 1,4 s, y de 1,8 s con dos navegadores a la vez. Dentro de WSL el servidor responde en milisegundos. La causa no se confirmó; no incumple AC-11 |
| H-6 | Baja | Starlette avisa que su cliente de pruebas con `httpx` está en desuso |
| H-7 | Baja | El registro de revisión del bloque 3 no dice cuántos tests fallaban antes de implementar |
| H-8 | Advertencia | F-VER-07 y F-VER-08: DAW no ejecutó los tests ni midió la cobertura, porque no hay `.daw/config.yml`. Las corridas son las de los verificadores |

## Mejoras futuras

La usuaria aceptó los hallazgos no bloqueantes el 2026-12-29 y pidió dejarlos documentados. No forman
parte de FEAT-002; cada una necesita su propio ticket. En orden de prioridad:

1. Test que cambie el texto del buscador antes de pedir el diagnóstico (H-1).
2. Test que fije que el servidor escucha solo en 127.0.0.1 (H-2).
3. Tests de los detalles visuales y de respuesta que hoy no están cubiertos (H-3 y H-4).
4. Configurar DAW para que ejecute los tests y mida la cobertura (H-8).
5. Reemplazar `httpx` por `httpx2` en los tests, si se confirma que conviene (H-6).
6. Antes de usar secretos o datos reales: agregar `.env` a `.gitignore` y restringir el encabezado
   `Host` (docs/daw/security/sast-FEAT-002.md).
7. Investigar las demoras aisladas desde Chrome de Windows, si molestan en el uso (H-5).

## Sin verificar
- El inicio sin paquetes en caché, que tarda más, y en un equipo sin uv ni Node.
- Otros navegadores, un teléfono físico y un lector de pantalla real.

Result: PASSED
