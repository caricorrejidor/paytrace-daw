# Spec FEAT-001: Diagnosticar transferencia rechazada por fondos insuficientes (AM04)

**OpenSpec change:** openspec/changes/feat-001-diagnostico-am04

| Field | Value |
|-------|-------|
| Ticket | FEAT-001 |
| Tier | FEATURE |
| Date | 2026-12-28 |
| Spec loops | 2 |
| Loops since last human decision | 0 |

## Summary
Dos módulos: `app/dominio.py` define los datos y `app/diagnostico.py` contiene una función pura,
`diagnosticar(operacion)`. La función aplica las reglas en un orden fijo, sin leer el reloj, archivos
ni red. No se agregan dependencias de ejecución. `pytest` y `pytest-cov` entran solo para desarrollo:
el primero es el test runner de `AGENTS.md` y el segundo mide la cobertura que ese archivo pide.

Decisiones de diseño:

- **Funciones y condiciones simples, sin motor de reglas:** hay una sola causa para diagnosticar.
- **Excepción para el caso no cubierto:** cumple "errores explícitos, sin ocultar fallos" y evita un diagnóstico a medias.
- **Evento sin momento ni emisor como campos:** ninguna regla de este ticket los usa. El tipo de evento ya distingue un rechazo en origen de uno del banco destino. Se agregan cuando un ticket los necesite.
- **FastAPI, Uvicorn y HTTPX no se instalan:** no hay API en este ticket.

## Coverage: change → blocks
| Requirement | Covered by |
|---|---|
| FR-01 | Block 1, Block 2 |
| FR-02 | Block 2 |
| FR-03 | Block 2 |
| FR-04 | Block 2 |
| FR-05 | Block 2 |
| FR-06 | Block 2 |
| NFR-01 | Strategy: función pura sobre datos inmutables, sin reloj ni aleatoriedad (Block 1 y Block 2); se verifica con 5 pedidos por cada operación de prueba |

## Dependencies between blocks
Block 2 depende de Block 1: usa sus tipos. Orden: Block 1 → Block 2.

## Block 1 — Base del proyecto y modelo de dominio

**Files**
- `pyproject.toml` (new) — Python 3.12, dependencias de desarrollo y configuración de Pytest y cobertura
- `uv.lock` (new) — versiones y hashes, generado por `uv`
- `.gitignore` (modified) — agrega `.venv/`, `__pycache__/`, `.pytest_cache/`, `.coverage` y `coverage.json`, fuera del bloque de DAW
- `app/dominio.py` (new) — tipos del dominio
- `tests/test_dominio.py` (new) — tests del modelo

**Logic**
Prepara los tipos que FR-01 a FR-06 necesitan.

- `pyproject.toml`: `requires-python = ">=3.12,<3.13"`; el proyecto no se empaqueta (`tool.uv.package = false`); Pytest encuentra `app/` con `pythonpath = ["."]`.
- `uv run pytest` mide la cobertura de `app/` y genera `coverage.json`. No corta por un total, porque ese número mezcla líneas y ramas y haría fallar las corridas parciales.
- Líneas, ramas y funciones se calculan por separado desde `coverage.json` y se comparan con 80 %. Una función está cubierta si se ejecutó al menos una de sus líneas.
- Los tipos usan `StrEnum` y `dataclass(frozen=True)` de la biblioteca estándar.

**Data model**
Estructuras en memoria, sin base de datos: no hay FK ni index.

- `EstadoOperacion`: `OK`, `FALLIDA`, `PENDIENTE`.
- `CodigoMotivo`: `AM04`, `AC01`, `AB05`.
- `TipoEvento`: `ORDEN_ENVIADA`, `DEBITO_ORIGEN`, `RECHAZO_ORIGEN`, `RECHAZO_DESTINO`, `RECHAZO_TIMEOUT`, `REVERSA_DEBITO`, `ACREDITACION_DESTINO`.
- `Evento`: `id: str` (not null, unique dentro del trace), `tipo: TipoEvento` (not null), `codigo_motivo: CodigoMotivo | None` (nullable, default `None`).
- `Operacion`: `id: str` (not null, unique), `estado: EstadoOperacion` (not null), `trace: tuple[Evento, ...]` (not null, en orden cronológico, puede estar vacío).
- `Diagnostico`: `causa: str` (not null), `eventos_citados: tuple[str, ...]` (not null, puede estar vacío), `recomendacion: str` (not null), `evidencia_recomendacion: tuple[str, ...]` (not null, puede estar vacío).

Los eventos del proveedor que menciona el PRD no se incluyen: ninguna regla de este ticket los usa.

Quien construye la operación usa los enums y una tupla, con IDs únicos y el trace ordenado. En este
ticket son los datos fijos de los tests; `dataclass` no comprueba esas condiciones al ejecutar.

**Input validation**
- `codigo_motivo`, `tipo` y `estado`: solo los valores de sus listas cerradas. Se validan al convertir un texto a su enum.

**Error handling**
- Código de motivo desconocido — `CodigoMotivo("XX00")` falla con `ValueError`; el error no se captura.

**Required tests**
- [ ] `tests/test_dominio.py::test_operacion_es_inmutable` — respalda AC-07: modificar una operación o su evento falla
- [ ] `tests/test_dominio.py::test_codigo_motivo_desconocido_rechazado` — código inválido rechazado con error (sad path)

**Completion criterion**
Los dos tests pasan con `uv run pytest` en Python 3.12, y la salida muestra la cobertura de líneas y
ramas de `app/dominio.py`.

## Block 2 — Diagnóstico

**Files**
- `app/diagnostico.py` (new) — reglas, textos y error de caso no cubierto
- `tests/test_diagnostico.py` (new) — operaciones simuladas fijas y tests de los criterios

**Logic**
Implementa FR-01 a FR-06 y NFR-01 en `diagnosticar(operacion: Operacion) -> Diagnostico`.

Un evento es clave solo si coinciden tipo y código: `RECHAZO_ORIGEN` con `AM04`, `RECHAZO_DESTINO`
con `AC01` o `RECHAZO_TIMEOUT` con `AB05`. Son movimientos de dinero `DEBITO_ORIGEN`,
`REVERSA_DEBITO` y `ACREDITACION_DESTINO`.

Las reglas se evalúan en este orden y gana la primera que se cumple:

| Paso | Condición | Resultado |
|---|---|---|
| 1 | El estado no es `FALLIDA` | `CasoNoCubiertoError` (FR-06) |
| 2 | Ningún evento clave | No concluyente, sin citas (FR-03) |
| 3 | Más de un evento clave | No concluyente, cita solo los eventos clave (FR-04) |
| 4 | El único evento clave no es AM04 | `CasoNoCubiertoError` (FR-06) |
| 5 | Hay movimientos de dinero | No concluyente, cita el AM04 y esos movimientos (FR-05) |
| 6 | Ninguna de las anteriores | Fondos insuficientes, cita el AM04 (FR-01, FR-02) |

Las citas se arman recorriendo el trace, así conservan su orden. Los textos son constantes del
módulo, iguales a los del change. La evidencia de la recomendación es siempre una tupla vacía.

**Data model**
- Reutiliza `Operacion`, `Evento` y `Diagnostico` de Block 1, sin cambios de esquema; restricciones como se declaran allí: not null, unique, nullable y default `None` en `codigo_motivo`; sin FK ni index.

**Input validation**
- `operacion`: tipo `Operacion`, con estado, tipos de evento y códigos de las listas cerradas de Block 1. Un rechazo cuyo código no corresponde a su tipo no es un evento clave y, si acompaña a un AM04 válido, no cambia el resultado.

**Error handling**
- Operación OK o pendiente — `CasoNoCubiertoError` con el mensaje fijo "caso no cubierto"; no se devuelve diagnóstico.
- Único evento clave AC01 o AB05 — el mismo `CasoNoCubiertoError` y el mismo mensaje; no se devuelve diagnóstico.

**Required tests**
- [ ] `tests/test_diagnostico.py::test_am04_indica_causa_y_cita_el_rechazo` — validates AC-01, también con un rechazo mal codificado además del AM04
- [ ] `tests/test_diagnostico.py::test_am04_recomienda_y_deja_evidencia_vacia` — validates AC-02
- [ ] `tests/test_diagnostico.py::test_sin_evento_clave_es_no_concluyente` — validates AC-03: trace vacío, solo orden enviada, con reversa, y rechazo cuyo código no corresponde a su tipo
- [ ] `tests/test_diagnostico.py::test_eventos_clave_en_conflicto_se_citan_en_orden` — validates AC-04: códigos iguales, distintos, y con una reversa que no se cita
- [ ] `tests/test_diagnostico.py::test_am04_con_movimiento_de_dinero_es_no_concluyente` — validates AC-05: débito, reversa y acreditación, antes y después del AM04, y varios a la vez
- [ ] `tests/test_diagnostico.py::test_operacion_sin_fallo_rechazada_por_caso_no_cubierto` — validates AC-06: error con el mensaje exacto "caso no cubierto", con operación OK y pendiente (sad path)
- [ ] `tests/test_diagnostico.py::test_ac01_o_ab05_rechazada_por_caso_no_cubierto` — validates AC-06: error con el mismo mensaje exacto, con cada código (sad path)
- [ ] `tests/test_diagnostico.py::test_cinco_pedidos_dan_el_mismo_resultado` — validates AC-07: 5 pedidos por cada operación de prueba; en las no cubiertas, el mismo error

**Completion criterion**
Los 8 tests pasan, `app/diagnostico.py` importa solo la biblioteca estándar y `app.dominio`, y la
cobertura de líneas, ramas y funciones es de al menos 80 % cada una.

## Final verification
- `uv run pytest` termina sin fallos ni tests omitidos.
- Cobertura de `app/`: líneas, ramas y funciones con 80 % o más, cada una por separado.
- Una métrica que no se puede calcular se informa como "no medida" y no cuenta como aprobada (decisión de la usuaria, 2026-12-28).
- Los 7 criterios del change tienen al menos un test que pasa.
- Todos los datos de los tests son simulados.

Comando para comprobar los tres umbrales, después de `uv run pytest`:

```bash
uv run python - <<'PY'
import json

datos = json.load(open("coverage.json"))
total = datos["totals"]
funciones = [
    f["summary"]["covered_lines"] > 0
    for archivo in datos["files"].values()
    for nombre, f in archivo.get("functions", {}).items()
    if nombre
]
metricas = {
    "lineas": total.get("percent_statements_covered") if total.get("num_statements") else None,
    "ramas": total.get("percent_branches_covered") if total.get("num_branches") else None,
    "funciones": 100 * sum(funciones) / len(funciones) if funciones else None,
}
for nombre, valor in metricas.items():
    if valor is None:
        print(f"{nombre}: no medida")
    else:
        print(f"{nombre}: {valor:.2f} % - {'cumple' if valor >= 80 else 'no cumple'}")
PY
```
