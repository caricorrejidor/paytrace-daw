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

## Incidentes del proceso

- **Marcador de bloque adelantado.** Al entrar en CODE, Claude marcó `1/2`, que significa "bloque 1
  terminado". DAW lo aceptó porque quedaban en `.daw-work/` las revisiones de FEAT-003, y no permite
  retrocederlo. En ese bloque el hook no exigió por su cuenta el test en rojo antes del código. El
  orden se cumplió igual: el recibo rojo es de las 10:01:11 y `app/bandeja.py` se creó a las 10:01:26.
  Las dos revisiones del bloque son posteriores y propias de FEAT-004.
- **Regreso a PLAN.** Al empezar el bloque 2, DAW leía como tests dos textos de la spec que no lo son.
  Se volvió a PLAN para corregir la redacción, sin cambiar requisitos ni diseño. Los tests del bloque
  ya estaban escritos; el código de producción se escribió después del recibo rojo.
