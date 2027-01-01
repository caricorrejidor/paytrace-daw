# Decisiones de FEAT-004

Decisiones técnicas que no estaban en la spec. "Claude, por delegación" significa que la usuaria
autorizó las decisiones técnicas, no que haya revisado esta.

| Decisión | Quién | Fecha | Bloque |
|---|---|---|---|
| Si el primer evento no tiene fecha, la operación queda sin fecha: no se busca en los siguientes. La carga exige la fecha, así que hoy no ocurre | Claude, por delegación | 2026-12-30 | 1 |
| El test de tiempo comprueba también que la respuesta traiga sus datos. Así falla antes de implementar, por el campo faltante y no por el tiempo | Claude, por delegación | 2026-12-30 | 1 |
| `prepararBandeja` recibe `{estado, codigo}`, donde el texto vacío es "Todos"; `opcionesDe` devuelve `{estados, codigos}` en orden alfabético | Claude, por delegación | 2026-12-30 | 2 |
| Si la API no devuelve operaciones, el aviso dice "Mostrando 0 de 0 operaciones" y no aparece "Quitar filtros": no hay filtros que culpar. Con los datos actuales no ocurre | Claude, por delegación | 2026-12-30 | 2 |
| El filtro de estado muestra la inicial en mayúscula, como la tabla. Es solo visual: el dato no cambia | Claude, por delegación | 2026-12-30 | 2 |
| H1, H3 y H5 se corrigen en este ticket; H2 y H4 se postergan. Motivos textuales en el Pull Request #7 | Carina | 2026-12-30 | 3 |
| H3 se resuelve con el título "Códigos en el recorrido", sin sumar a la API el evento de origen: ese dato ya se ve en el recorrido | Claude, por delegación | 2026-12-30 | 3 |
| Además del corte de 1100 px, se restituye el mínimo de 14 px de FEAT-002, que la review no había señalado | Claude, por delegación | 2026-12-30 | 3 |
| Las filas se apilan según el ancho de la lista (`@container`) y no el de la ventana: a 1024 px la lista ocupa todo el ancho y las columnas entran | Claude, por delegación | 2026-12-30 | 3 |
| Vitest procesa el CSS (`css: true`), porque por defecto lo entrega vacío y los tests de la hoja de estilos no comprobarían nada | Claude, por delegación | 2026-12-30 | 3 |
| En las filas apiladas, un lector de pantalla puede anunciar dos veces el rótulo. Se acepta: así el dato conserva su rótulo aunque un navegador no exponga los encabezados | Claude, por delegación | 2026-12-30 | 3 |
| A1 se corrige en este ticket; A2 será un FIX independiente y prioritario; A3 a A8 se postergan. Detalle en `docs/mejoras-futuras.md` | Carina | 2026-12-31 | 4 |
| Una sola operación inválida rechaza la lista completa: una lista parcial haría creer que no falta ninguna | Claude, por delegación | 2026-12-31 | 4 |
| La comprobación se limita a `/api/operaciones`. Las otras dos respuestas quedan en `docs/mejoras-futuras.md` | Claude, por delegación | 2026-12-31 | 4 |
| No se comprueban IDs repetidos ni días inexistentes: la API no puede emitirlos | Claude, por delegación | 2026-12-31 | 4 |
| Después del rojo se sumaron dos casos al test de formato inválido: una fecha dentro de una lista y un año con más de cuatro dígitos. Los pidieron las pruebas con mutaciones | Claude, por delegación | 2026-12-31 | 4 |
| Se confirman las decisiones sobre H1 a H5 y A1 a A8, incluido rechazar la lista completa cuando una operación tiene un formato inválido. Se suma A9 como mejora prioritaria | Carina, en su revisión de L11 | 2027-01-01 | Todos |

## Incidentes del proceso

- **Marcador de bloque adelantado.** Al entrar en CODE, Claude marcó `1/2`, que significa "bloque 1
  terminado". DAW lo aceptó porque quedaban en `.daw-work/` las revisiones de FEAT-003, y no permite
  retrocederlo. En ese bloque el hook no exigió por su cuenta el test en rojo antes del código. El
  orden se cumplió igual: el recibo rojo es de las 10:01:11 y `app/bandeja.py` se creó a las 10:01:26.
  Las dos revisiones del bloque son posteriores y propias de FEAT-004.
- **Regreso a PLAN.** Al empezar el bloque 2, DAW leía como tests dos textos de la spec que no lo son.
  Se volvió a PLAN para corregir la redacción, sin cambiar requisitos ni diseño. Los tests del bloque
  ya estaban escritos; el código de producción se escribió después del recibo rojo.
- **Segundo regreso a PLAN (Block 4).** DAW leía `Z` como nombre de un test, porque la spec no ponía los
  nombres entre comillas invertidas. Se corrigió la redacción, sin cambiar requisitos ni diseño. Los tests
  ya estaban escritos en CODE; `frontend/src/api.ts` se modificó después del recibo rojo.
