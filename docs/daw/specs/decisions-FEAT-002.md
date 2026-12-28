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
| Al elegir una operación de la lista, el buscador se vacía; tras una búsqueda, el texto se conserva | Usuaria | 2026-12-28 | 3 |
| El diseño visual final reemplaza al aprobado antes para el bloque 3 | Usuaria | 2026-12-28 | 3 |

Hallazgo aceptado sin cambios: un JSON con miles de niveles anidados termina en `RecursionError` y no
en `DatosInvalidosError`. La aplicación tampoco inicia en ese caso.

## Dirección visual — bloque 3

Diseño final aprobado por la usuaria el 2026-12-28. Reemplaza a la primera dirección visual.

**Idea central:** el amarillo es solo para la evidencia citada. Nunca se usa en avisos, botones, foco,
selección ni carga, y no aparece antes de la respuesta.

| Color | Valor | Uso |
|---|---|---|
| Fondo | `#121316` | Página, y texto sobre claro o amarillo |
| Panel | `#1b1d21` | Carril con eventos, fila elegida, botón en espera |
| Línea | `#34373d` | Separadores y borde del carril vacío |
| Control | `#7b7e85` | Bordes de controles y línea del recorrido |
| Texto | `#ece9e2` y `#a9a69e` | Principal, botón y foco; secundario |
| Evidencia | `#f2d14b` | Solo evidencia citada |
| Falla | `#ff7a66` | Fallida, rechazo, código de motivo y errores |
| OK | `#8cc8e8` | Estado OK |

- **Tipografía:** IBM Plex Sans; IBM Plex Mono solo para IDs, horas, demoras y códigos. Causa y
  "Diagnóstico" entre 32 y 52 px; ID de la operación, 24; recomendación, 20; sección, 18; evento, 17; texto, 16;
  hora y fecha, 15; etiquetas, 14, que es el mínimo.
- **Fuentes:** archivos del paquete público `@fontsource/ibm-plex-*` 6.0.1, copiados sin instalarlo
  (licencia OFL 1.1). Se comprobó que son idénticos a los originales.
- **Pesos:** 600 en títulos y botones, 500 en IDs, horas, estados y recomendación, 400 en el resto.
  Interlineado de 1,5 en el texto y 1,05 en la causa.
- **Medidas:** buscador en la barra superior; lista lateral de 248 px; operación de hasta 1560 px; margen
  lateral entre 16 y 56 px; 4 px entre carriles. Columna de horas de 116 px, 88 en tablet y 84 en celular;
  línea del recorrido a 32, 24 y 14 px del borde.
- **Diagnóstico según el ancho:** dos columnas y 222 px de alto reservados desde 900 px; por debajo, una
  columna y alto libre. Por debajo de 760 px, el botón ocupa todo el ancho.
- **Formas:** radio de 3 px en controles y 2 px en evidencia; sin sombras ni degradados decorativos.
- **Controles:** 44 px de alto; "Pedir diagnóstico", 48. Los enlaces a evidencia miden 44 px por debajo de
  1100 px y 32 desde ahí.
- **Estados:** fallida con cruz, OK con tilde y pendiente en color secundario, sin ícono.
- **Recorrido:** rechazo con cruz, reversa con flecha de retorno y el resto con un punto. El alto entre
  eventos es `24 + min(segundos, 20) * 8` px: una ayuda visual, no una escala exacta.
- **Movimiento:** cambios de 150 ms, resaltado de la evidencia de 600 ms y una línea animada durante la
  espera. Se desactiva si el sistema lo pide. No se agregan demoras artificiales.
- **Accesibilidad:** uso completo con teclado, foco visible, y emisor y evento citado como texto para
  lectores de pantalla.
- **Fecha:** se muestra la del primer evento; una operación que cruce la medianoche no indica el cambio de día.
