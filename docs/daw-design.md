# Diseño del flujo de trabajo: DAW en PayTrace

DAW 0.57.1, sin modificaciones. Basado en FEAT-001 (PR #2) y FEAT-002 (PR #3), de diciembre de 2026.

## 1. Camino elegido y justificación

**Conservamos DAW oficial, sin adaptarlo.**

> Prefiero conservar DAW oficial porque priorizo la trazabilidad, la mantenibilidad y la
> confiabilidad del proceso por encima de personalizaciones innecesarias.
>
> — Carina Correjidor

| Alternativa | Decisión | Motivo |
|---|---|---|
| **DAW oficial** | ✅ Elegida | Llevó dos features de la clasificación al merge |
| DAW modificado | ❌ | Habría que mantener los cambios en cada actualización, y DAW avisaría de la diferencia en cada sesión |
| Flujo propio | ❌ | Habría que construir y probar controles que DAW ya tiene |

En la lección 12 probamos una modificación en una copia aislada: bloquear el código en CLOSEOUT.
Funcionó, y DAW detectó el cambio (drift). Después restauramos el archivo original.

**Costos que aceptamos:**

- En CLOSEOUT, no tocar código sigue siendo una regla de disciplina.
- QUICK-FIX no es utilizable en esta versión.
- La lista de tickets muestra FEAT-001 y FEAT-002 como `active`, aunque están cerrados.

## 2. Fases y propósito

```mermaid
flowchart LR
    IDLE --> CLASSIFY --> DEFINE
    DEFINE -->|define| PLAN
    PLAN -->|spec, threat| CODE
    CODE -->|tests, sast| VERIFY
    VERIFY -->|verify| CLOSEOUT
    CLOSEOUT -->|commit, pr| IDLE
    PLAN -.-> DEFINE
    CODE -.-> PLAN
    VERIFY -.-> CODE
    CLOSEOUT -.-> VERIFY
```

Las líneas continuas avanzan y muestran los gates que exigen. Las punteadas retroceden y anulan
aprobaciones. El diagrama corresponde a FEATURE y FIX.

| Fase | Propósito | Resultado en PayTrace |
|---|---|---|
| IDLE | Esperar un pedido, sin ticket abierto. Las consultas (QUERY) se responden acá | Estado actual |
| CLASSIFY | Decidir el tier, el ticket y la autonomía | Dos FEATURE en `assisted` |
| DEFINE | Acordar **qué** se construye | Requisitos y criterios en `openspec/` |
| PLAN | Decidir **cómo**, y qué puede salir mal | Spec, Threat Model y ADR-001 |
| CODE | Construir por bloques, con tests y revisiones | 2 bloques en FEAT-001 y 3 en FEAT-002 |
| VERIFY | Comprobar el resultado contra los requisitos | 7 y 12 criterios verificados |
| CLOSEOUT | Integrar y dejar registro | CHANGELOG y PR #2 y #3 |

## 3. Tiers y autonomía por defecto

**Por defecto: QUERY para consultas, FEATURE para funcionalidades y FIX para defectos. Los tickets se
trabajan siempre en `assisted`.**

### Lo que usamos

| Opción | Para qué | Qué exige |
|---|---|---|
| **QUERY** | Preguntas y análisis, sin cambiar código | Nada: solo lectura, sin ticket, fases ni gates |
| **FEATURE** | Cambios en lo que ve la persona usuaria, una API o la arquitectura | Las fases y los gates de la sección 2 |
| **FIX** | Defectos, sin cambiar el comportamiento visible ni las interfaces públicas | Lo mismo que FEATURE, más causa raíz y plan de reversión. Todavía no lo usamos |
| **`assisted`** | Modo de trabajo de todos los tickets | Cada avance espera a una persona |

QUERY se resuelve en IDLE y no modifica el estado de ningún ticket. Así analizamos, por ejemplo, las confirmaciones
humanas de los dos tickets.

### Lo que excluimos y qué perdemos

| Opción | Por qué la excluimos | Qué perdemos | Qué hacemos en su lugar |
|---|---|---|---|
| **QUICK-FIX** | Cuenta los registros de DAW en su límite de 10 líneas: en el ensayo sumó 89, con 0 de código | Un carril rápido, sin PLAN ni VERIFY, para cambios mínimos | FIX o FEATURE, aunque sea más trabajo para una sola línea |
| **FREE** | Trabaja sin gates ni informes | Rapidez para experimentar dentro del proyecto | Experimentos en una copia o un laboratorio aparte |
| **DISCOVERY** | DAW lo retiró para los tickets nuevos | Una etapa formal de exploración, con su concepto, sus requisitos y su cierre | `/daw-explore`, que no abre un ticket para explorar |
| **`minimal`** | No espera aprobación entre fases ni antes de cada commit | Velocidad y trabajo sin supervisión continua | `assisted`, con más pausas |

`minimal` no es un tier, sino un modo de autonomía. Conserva los mismos gates.

**Por qué `assisted`:** los dos tickets tuvieron 28 confirmaciones humanas y 20 fueron decisiones de
contenido. Una de ellas, aprobar otro diseño visual, obligó a volver de CODE a PLAN.

**Alcance:** excluir QUICK-FIX, FREE y `minimal` es un acuerdo del proyecto. DAW no impide elegirlos.
Revisaremos QUICK-FIX si una versión futura corrige el conteo.

## 4. Gates

Un gate es una condición que DAW comprueba antes de avanzar. Si falta la evidencia, rechaza el paso.

| Gate | Condición verificable | Evidencia | Habilita |
|---|---|---|---|
| `define` | Los requisitos pasan `validate_prd.py` | Recibo `prd-validated-…` | DEFINE → PLAN |
| `spec` | La spec pasa `validate_spec.py` | Recibo `spec-validated-…` | PLAN → CODE |
| `threat` | El Threat Model pasa `validate_threat.py` | Recibo `threat-validated-…` | PLAN → CODE |
| `tests` | El informe está completo y no tiene fallas | Recibo `tests-validated-…` | CODE → VERIFY |
| `sast` | El informe cubre las 17 categorías, sin fallas bloqueantes | Recibo `sast-validated-…` | CODE → VERIFY |
| `verify` | El veredicto cubre todos los criterios y bloques | Recibo `verify-validated-…` | VERIFY → CLOSEOUT |
| `commit` | No quedan cambios sin commit en archivos versionados, salvo los registros de DAW | Respuesta de Git | CLOSEOUT → IDLE |
| `pr` | Existe un PR abierto o integrado | Respuesta de GitHub | CLOSEOUT → IDLE |

**El recibo vale para un contenido exacto.** En FEAT-001 editamos la spec ya validada y DAW rechazó el
paso a CODE hasta revalidarla. Lo probamos con la vista previa, sin cambiar de fase:

| Momento | Sello | Paso a CODE |
|---|---|---|
| Validada | `8943f6170179` | Aceptado |
| Editada | `5646c0dd271c` | Rechazado |
| Revalidada | `5646c0dd271c` | Aceptado |

**Qué no prueban los gates:**

- Los seis recibos certifican que el documento está completo, no que su contenido sea cierto.
- DAW no ejecutó nuestros tests: lo hicieron los agentes. Por eso VERIFY dejó las advertencias
  F-VER-07 y F-VER-08.
- Si GitHub no responde, el gate `pr` no bloquea.

## 5. Hooks obligatorios frente a reglas de disciplina

Un hook se ejecuta solo y puede rechazar una acción. Una regla de disciplina depende de que se cumpla.

### Lo que DAW bloquea

| Control | Dónde actúa |
|---|---|
| Escribir código en IDLE, CLASSIFY, DEFINE, PLAN o VERIFY | Hook previo a la escritura |
| Modificar DAW, en cualquier fase | Hook previo a la escritura |
| Cambiar la spec o el Threat Model con su gate aprobado | Hook previo a la escritura |
| Editar a mano el estado del ticket | Hook previo, y revisión posterior del estado |
| Hacer un commit sin haber mostrado el mensaje, en `assisted` | Hook previo a los comandos |
| Hacer un merge sin haber mostrado la propuesta, en cualquier modo | Hook previo a los comandos |
| Avanzar sin gates, o dos fases en un mismo turno en `assisted` | `transition.py`, el programa que cambia de fase |

### Lo que DAW solo avisa

| Situación | Aviso |
|---|---|
| Un archivo de DAW cambió desde la instalación (drift) | Al iniciar la sesión |
| Se escribió código por terminal en una fase que no lo permite | Después del comando |

### Lo que depende de la disciplina

| Regla | Por qué no alcanza el hook |
|---|---|
| No escribir código en CLOSEOUT | La versión oficial lo permite |
| No escribir código desde la terminal | Los hooks de escritura no ven esos cambios antes de que ocurran |
| No cambiar los requisitos fuera de DEFINE | Se pueden editar, pero la aprobación se pierde |
| Que revise alguien que no escribió el código | DAW exige el archivo de revisión, no su independencia |
| Leer antes de aprobar | DAW detecta un mensaje, no la comprensión |

Los hooks que bloquean actúan sobre las herramientas de Claude. No controlan lo que una persona edita
por su cuenta.

## 6. State y ejemplo real de una transición

El estado de cada ticket está en `daw/tickets/<ID>/state.json`, dentro de su rama. Solo lo escribe DAW.

| Campo | Qué guarda |
|---|---|
| `phase` | Fase actual |
| `tier` y `autonomy` | Carril y modo de trabajo |
| `gates` | Aprobaciones vigentes |
| `block` | Avance dentro de CODE |
| `history` | Pasos realizados: solo se agregan, no se reescriben |

**Ejemplo: FEAT-002 vuelve a PLAN y regresa a CODE.** El bloque 3 de la spec contradecía el diseño
visual aprobado.

| | Antes | Vuelta a PLAN | Regreso a CODE |
|---|---|---|---|
| Commit | – | `3e7124e` | `158eeee` |
| Hora (UTC, 28/12/2026) | – | 14:21:24 | 16:31:22 |
| `phase` | CODE | PLAN | CODE |
| `define` | ✅ | ✅ | ✅ |
| `spec` | ✅ | Anulado | ✅ Con recibo nuevo |
| `threat` | ✅ | Anulado | ✅ Con recibo nuevo |

Entrada agregada al historial en el regreso. Se omite el campo `by`, que contiene un correo:

```json
{
  "timestamp": "2026-12-28T16:31:22Z",
  "from": "PLAN",
  "to": "CODE",
  "action": "spec del Block 3 corregida y aprobada; W-SPEC-02 aceptada, tres bloques",
  "tier": "FEATURE",
  "ticket": "FEAT-002",
  "what": "openspec"
}
```

Volver atrás tuvo un costo: hubo que ganar de nuevo las dos aprobaciones. Así el código no avanzó con
un diseño vencido.

## 7. Seguridad

**Los controles realizados no encontraron vulnerabilidades. Eso no garantiza que no existan:** cada
control cubre solo lo que analiza, en el momento en que se hizo.

| Control | Pregunta | Fase | Estado |
|---|---|---|---|
| **Threat Model** | ¿Qué puede salir mal en este diseño? | PLAN | Obligatorio en FEATURE y FIX |
| **SAST** | ¿El código tiene patrones inseguros? | CODE | Obligatorio en FEATURE y FIX |
| **DAST** | ¿Se puede atacar la aplicación en ejecución? | – | No incluido en DAW ni realizado |

### Threat Model

Se identificaron 4 riesgos en FEAT-001 y 5 en FEAT-002, todos con una mitigación definida. Dos
ejemplos:

| Riesgo | Mitigación |
|---|---|
| Afirmar que no hubo débito cuando el trace muestra movimientos de dinero | Regla de contradicción, con su test |
| Acceso a la API desde otro equipo de la red | El servidor escucha solo en `127.0.0.1` |

Una mitigación reduce un riesgo identificado. No cubre los que no se nos ocurrieron.

### SAST

Los dos informes revisaron 17 categorías y no registraron vulnerabilidades. Se usaron Bandit y
pip-audit, npm audit en FEAT-002 y lectura del código.

| Límite | Consecuencia |
|---|---|
| Las auditorías de dependencias buscan vulnerabilidades ya conocidas | Una publicada después no aparece |
| Parte de la revisión fue una lectura hecha por IA | Puede omitir problemas |
| El gate valida el informe, no el código | Un informe completo puede estar equivocado |

### DAST

En FEAT-002 hicimos comprobaciones puntuales con la aplicación iniciada:

- Los pedidos con `..` codificado respondieron 404.
- `/docs` y `/openapi.json` respondieron 404.
- El encabezado CSP estaba presente.

Eso no equivale a un DAST, que recorre la aplicación de forma sistemática con una herramienta
específica.

Hoy lo dejamos fuera porque PayTrace es local, usa datos simulados y su API solo permite lecturas.
**Habrá que incorporarlo antes de** publicarlo en una red, usar datos reales o agregar autenticación u
operaciones de escritura.

### Pendientes conocidos, de severidad baja

- Agregar `.env` a `.gitignore` antes de usar secretos.
- Restringir el encabezado `Host` si el uso deja de ser local.
