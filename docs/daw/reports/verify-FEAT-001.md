# Verification FEAT-001

| Field | Value |
|---|---|
| Module | app/dominio.py, app/diagnostico.py |
| Line coverage | 100% |
| Branch coverage | 100% |
| Function coverage | 100% |
| Coverage floor | 80% (AGENTS.md §Testing) |
| Lint | no aplica: AGENTS.md declara Ruff como "por incorporar" y no hay type checker configurado |

Verificación hecha el 2026-12-28 sobre el commit `6000996` por un agente que no escribió el
código, en una copia del repositorio con un entorno nuevo. `uv run pytest`: 59 casos aprobados,
ninguno omitido. La suite también pasa con otro orden de ejecución y por archivo suelto.

Cobertura: 61 de 61 líneas, 10 de 10 ramas y 2 de 2 funciones.

## Acceptance criteria
- ✅ AC-01 — `test_am04_indica_causa_y_cita_el_rechazo` (app/diagnostico.py, `diagnosticar`)
- ✅ AC-02 — `test_am04_recomienda_y_deja_evidencia_vacia`
- ✅ AC-03 — `test_sin_evento_clave_es_no_concluyente`
- ✅ AC-04 — `test_eventos_clave_en_conflicto_se_citan_en_orden`
- ✅ AC-05 — `test_am04_con_movimiento_de_dinero_es_no_concluyente`
- ✅ AC-06 — `test_operacion_sin_fallo_rechazada_por_caso_no_cubierto` y `test_ac01_o_ab05_rechazada_por_caso_no_cubierto`
- ✅ AC-07 — `test_cinco_pedidos_dan_el_mismo_resultado` y `test_operacion_es_inmutable`

Los requisitos FR-01 a FR-06 y NFR-01 quedan cubiertos por esos criterios.

## Spec blocks
- ✅ Block 1 — 5 de 5 archivos y 2 de 2 tests
- ✅ Block 2 — 2 de 2 archivos y 8 de 8 tests

La sección "Final verification" de la spec se cumple completa.

## Tests
- ✅ Sad-path tests: `test_codigo_motivo_desconocido_rechazado`, `test_operacion_sin_fallo_rechazada_por_caso_no_cubierto` y `test_ac01_o_ab05_rechazada_por_caso_no_cubierto`

## Quality
- ✅ W-VER-01 — sin código muerto ni imports sin usar
- ✅ W-VER-02 — lógica de negocio al 100 %
- ✅ W-VER-03 — sin tests frágiles

## Threat model
Las mitigaciones de R-01 a R-04 están implementadas. No hay nada fuera del alcance aprobado.

## Hallazgos no bloqueantes

| ID | Severidad | Hallazgo |
|---|---|---|
| H-1 | Baja | Ningún caso de test tiene tres o más eventos clave. El código los cita bien, comprobado a mano, pero un cambio futuro podría romperlo sin que un test lo detecte |
| H-2 | Baja | El reporte SAST incluye `tests/` en su alcance, pero Bandit se ejecutó solo sobre `app/`. Sobre `tests/` da 11 avisos bajos por el uso normal de `assert`; no son vulnerabilidades |
| H-3 | Informativa | El reporte SAST dice que pip-audit revisó 8 paquetes. En Linux son 7, porque `colorama` es solo para Windows. El verificador auditó los 8 y no hay vulnerabilidades conocidas |
| H-4 | Informativa | Ningún test fija los textos de los enums. Hoy coinciden con `PRD.md`, y la spec no pide probarlos |
| H-5 | Informativa | No hay casos OK o pendientes con un AM04 en el trace. Comprobado a mano: da "caso no cubierto", como corresponde |
| H-6 | Advertencia | F-VER-07 y F-VER-08: DAW no ejecutó los tests ni midió la cobertura, porque no hay `.daw/config.yml`. Las corridas son las del verificador |
| H-7 | Informativa | El formato por defecto de Ruff cambiaría una expresión de `app/diagnostico.py`. Ruff no está incorporado |

Result: PASSED
