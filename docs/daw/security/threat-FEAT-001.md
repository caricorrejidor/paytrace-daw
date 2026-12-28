# Threat model FEAT-001: Diagnosticar transferencia rechazada por fondos insuficientes (AM04)

| Field | Value |
|-------|-------|
| Ticket | FEAT-001 |
| Spec | docs/daw/specs/spec-FEAT-001.md |
| Tier | FEATURE |
| Date | 2026-12-28 |

## Components
| Component | Source in the spec |
|---|---|
| `app/dominio.py` | Block 1 |
| `app/diagnostico.py` | Block 2 |

## Trust boundaries
- Código que llama → `diagnosticar` en `app/diagnostico.py`: cruza una `Operacion` con su trace. En este ticket solo la construyen los tests, con datos simulados fijos. No hay red, archivos, base de datos ni entrada de usuarios.
- Índice de paquetes → entorno de desarrollo: `uv` descarga `pytest` y `pytest-cov`.

## STRIDE analysis
### `app/dominio.py`
- **Spoofing:** no maneja identidades ni sesiones; `Operacion.id` identifica una transferencia simulada, no a una persona.
- **Tampering:** alterar el trace después de crearlo cambiaría la evidencia; las clases son inmutables y el trace es una tupla (R-01).
- **Repudiation:** no ejecuta acciones ni guarda datos, así que no hay operaciones que alguien pueda negar.
- **Information Disclosure:** el modelo no tiene campos para datos personales: ni nombre, ni CBU/CVU, ni importe.
- **Denial of Service:** solo define datos; no tiene bucles ni recursos que agotar.
- **Elevation of Privilege:** no define permisos ni roles, y no ejecuta contenido recibido en los eventos.

### `app/diagnostico.py`
- **Spoofing:** no autentica a quien llama; no hay acceso externo a `diagnosticar` en este ticket.
- **Tampering:** un trace contradictorio podría producir la afirmación falsa "No se debitó nada"; se responde "no concluyente" con los eventos citados (R-02).
- **Repudiation:** cada causa cita el ID del evento que la prueba, y el mismo trace da siempre el mismo resultado.
- **Information Disclosure:** el texto de `CasoNoCubiertoError` es fijo y no incluye el contenido de la operación (R-03).
- **Denial of Service:** recorre el trace una cantidad fija de veces, con costo lineal, sin esperas ni llamadas externas.
- **Elevation of Privilege:** compara valores de listas cerradas; no usa `eval`, comandos ni carga dinámica de código.

## Data classification
| Data | Class | At rest | In transit |
|---|---|---|---|
| `Operacion` y su trace (simulados) | public | no se guardan; los datos fijos de los tests están en el repositorio | no salen del proceso |
| `Diagnostico` | public | no se guarda | no sale del proceso |

## Risks and mitigations
| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | El trace cambia entre su creación y el diagnóstico | T | L | M | Clases inmutables y trace como tupla en `app/dominio.py`, con el test `test_operacion_es_inmutable`; quien construye la operación debe pasar una tupla, porque el tipo no se comprueba al ejecutar |
| R-02 | Afirmar que no hubo débito cuando el trace muestra movimientos de dinero | T | M | H | Regla de contradicción en `app/diagnostico.py`, con el test `test_am04_con_movimiento_de_dinero_es_no_concluyente` |
| R-03 | El error expone el contenido de la operación | I | L | L | Mensaje fijo en `CasoNoCubiertoError`, verificado en los tests de casos no cubiertos |
| R-04 | Una dependencia de desarrollo alterada ejecuta código en el equipo | T | L | H | Solo dos dependencias directas, con versiones y hashes fijados en `uv.lock` |

## Supply chain
`pytest` y `pytest-cov` son las únicas dependencias directas nuevas, y solo de desarrollo. La aplicación no
suma dependencias de ejecución. `uv.lock` fija versiones y hashes, también de las transitivas.

## Availability
No hay servicio publicado en este ticket. El costo de `diagnosticar` crece en forma lineal con el
trace; el límite de tamaño de la entrada corresponde al ticket que la exponga.
