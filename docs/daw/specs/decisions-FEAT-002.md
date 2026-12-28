# Decisiones de implementación — FEAT-002

| Decisión | Aprobó | Fecha | Bloque |
|---|---|---|---|
| Los campos desconocidos de `operaciones.json` se ignoran | Usuaria | 2026-12-28 | 1 |
| Se acepta una operación con el trace vacío; si es fallida, el motor la trata como "no concluyente" | Usuaria | 2026-12-28 | 1 |
| El ID de evento solo tiene que ser un texto no vacío; en los datos usa la forma `EV-0101` | Usuaria | 2026-12-28 | 1 |
| La carga no controla que el emisor corresponda al tipo de evento; un test lo comprueba en los datos actuales | Usuaria | 2026-12-28 | 1 |
| Una operación pendiente recibe el aviso de caso no cubierto; hoy no hay ninguna en los datos | Usuaria | 2026-12-28 | 2 |
| Si el ID llega repetido en la dirección, la API usa el último y lo valida igual | Usuaria | 2026-12-28 | 2 |
| Que haya diagnóstico o aviso, y no los dos, lo asegura `resolver_pedido`, no el constructor de `ResultadoDiagnostico` | Usuaria | 2026-12-28 | 2 |

Hallazgo aceptado sin cambios: un JSON con miles de niveles anidados termina en `RecursionError` y no
en `DatosInvalidosError`. La aplicación tampoco inicia en ese caso.
