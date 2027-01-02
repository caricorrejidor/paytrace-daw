# Change FEAT-005: Seguridad del repositorio

| Field | Value |
|-------|-------|
| Ticket | FEAT-005 |
| Tracker | none |
| Date | 2027-01-02 |
| Define loops | 0 |
| Loops since last human decision | 0 |

## Why
El repositorio es público y no tiene controles de seguridad automáticos. GitHub no avisa si se publica
una credencial, nadie recibe un aviso cuando una dependencia pasa a ser vulnerable, y el código, escrito
en gran parte por IA, no tiene un análisis de seguridad en cada cambio. La búsqueda de secretos se hace a
mano en cada ticket, así que protege lo que ya pasó y no lo que viene.

## Goals
- Que una credencial se detenga antes de quedar publicada.
- Que cada cambio reciba un análisis de secretos y de seguridad del código sin que una persona lo inicie.
- Que una dependencia vulnerable o desactualizada genere un aviso y una propuesta de corrección.
- Que un cambio con un problema grave de seguridad no se pueda integrar.

## What Changes
- GitHub rechaza la publicación de una credencial reconocible.
- Cada Pull Request muestra tres controles nuevos: uno de secretos y dos de seguridad del código, para
  Python y para JavaScript/TypeScript.
- Los mismos controles corren en cada actualización de `main` y una vez por semana.
- El repositorio avisa sobre dependencias vulnerables y propone actualizaciones.
- Los tres controles nuevos pasan a ser obligatorios para integrar, junto con los cinco actuales.
- La documentación del M7 incluye la lección 13, y el índice de hitos refleja lo ya publicado.

### Origen de los requisitos

| Requisito | Origen |
|---|---|
| FR-01 a FR-04, NFR-01 | Consigna de la lección 13 del M7, según el resumen de Carina |
| FR-02, AC-04 | Condición de Carina del 2027-01-02: un secreto dentro de un recibo de DAW también se detecta |
| FR-03, AC-05 | Condición de Carina del 2027-01-02: no excluir indiscriminadamente código ejecutable |
| FR-05, NFR-02 | Condición de Carina del 2027-01-02: controles nuevos obligatorios al estar comprobados, conservando los cinco actuales |
| FR-06 | Pedido de Carina del 2027-01-01: documentar L13 y actualizar el índice de hitos |

El resumen de la lección no reproduce el texto original del curso.

### Tamaño del ticket
Son diez criterios, más que los siete que DAW sugiere. Carina aprobó un solo ticket con tres bloques el
2027-01-02: los controles de la consigna se evalúan juntos y comparten la misma evidencia.

## Out of Scope
- Distribuir la aplicación con contenedores, el módulo 8, licencias, tags y releases.
- Las mejoras pendientes de DAW A2 y A9, y los hallazgos H-1 y H-2 de FEAT-003.
- Corregir vulnerabilidades que aparezcan: se informan a Carina antes de ampliar el alcance.
- Integrar actualizaciones de dependencias propuestas por los controles.
- Cambiar el comportamiento de PayTrace para el analista.
- Modificar o reescribir el historial, y contratar servicios pagos.

## Dependencies
- GitHub, como servicio que aplica los bloqueos, los avisos y los controles. Es gratuito para repositorios públicos.
- Los cinco controles de FEAT-003 y la protección de `main` de la lección 7.
- Los recibos de DAW, que contienen huellas de archivos parecidas a una credencial.

## Risks and Mitigations
- Una exclusión amplia esconde un secreto real: se limita a la huella conocida y a su ruta, y un control comprueba que otro secreto en ese archivo se detecta.
- La prueba de bloqueo publica un valor: se usa uno ficticio que ningún proveedor emitió, y si no hay bloqueo el trabajo se detiene.
- Un control pasa sin analizar nada: el de secretos demuestra en cada corrida que detecta un valor ficticio.
- Un control nuevo bloquea todo cambio futuro por error: se vuelve obligatorio recién después de verlo en verde, y se guarda la configuración anterior.
- Un componente externo de los controles cambia: se fija cada uno a una versión inmutable.

## Impact
- Affected specs: seguridad-del-repositorio (nueva)
