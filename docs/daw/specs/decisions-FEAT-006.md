# Decisiones de FEAT-006

Decisiones técnicas que no estaban en la spec. "Claude, por delegación" significa que la usuaria
autorizó las decisiones técnicas, no que haya revisado esta.

| Decisión | Quién | Fecha | Bloque |
|---|---|---|---|
| La licencia MIT cubre el código propio de PayTrace | Carina | 2027-01-02 | 1 |
| `compose.yaml` monta `/dev/mqueue` de solo lectura: en la primera corrida real era la única carpeta con escritura y NFR-01 pide cero | Claude, por delegación | 2027-01-02 | 1 |
| La imagen lleva también `rolldown/THIRD-PARTY-LICENSE`: el `LICENSE` de Rolldown remite a ese archivo | Claude, por delegación | 2027-01-02 | 1 |
| `.dockerignore` admite `app/*.py` y `app/datos/*.json`. Una subcarpeta nueva en `app/` pide ampliar la lista | Claude, por delegación | 2027-01-02 | 1 |
| `compose.yaml` no fija la plataforma. En un equipo ARM, Docker construiría una imagen ARM, que no se probó | Claude, por delegación | 2027-01-02 | 1 |
| El healthcheck usa el Python de la imagen base, porque solo necesita la biblioteca estándar | Claude, por delegación | 2027-01-02 | 1 |
| Las atribuciones remiten a los lockfiles en lugar de repetir versiones. Un cambio de titular o de licencia se revisa a mano | Claude, por delegación | 2027-01-02 | 1 |
| `THIRD_PARTY_NOTICES.md` no dice si MIT alcanza a los documentos de `docs/`: la aprobación habla solo del código. Definirlo queda pendiente de Carina | Claude, por delegación | 2027-01-02 | 1 |
| Los componentes de Rust de `pydantic-core` se atribuyen con la lista que trae el paquete, que no incluye el texto de cada licencia. Es un límite del paquete original | Claude, por delegación | 2027-01-02 | 1 |
| El `Dockerfile` no admite `# syntax=`, que descargaría una imagen sin fijar | Claude, por delegación | 2027-01-02 | 1 |
| La prueba admite los archivos de `app/` por nombre exacto. Un módulo nuevo se suma a `ARCHIVOS`; un patrón dejaría pasar un test | Claude, por delegación | 2027-01-02 | 2 |
| Los archivos de `.venv` se comparan con la lista que declara cada paquete, más estricta que la estructura que pide la spec | Claude, por delegación | 2027-01-02 | 2 |
| La prueba exige también el grupo 10001 y que ningún proceso pueda obtener privilegios nuevos | Claude, por delegación | 2027-01-02 | 2 |
| La prueba limpia también al empezar, por si una corrida anterior se cortó | Claude, por delegación | 2027-01-02 | 2 |
| `publicar.yml` solo se comprobó con `curl` y `docker` simulados. Publicar de verdad requiere el merge y la autorización de Carina | Claude, por delegación | 2027-01-02 | 2 |
| El README explica cómo descargar el proyecto: faltaba también para el inicio con Node.js | Claude, por delegación | 2027-01-02 | 3 |
| La fila de cierre de FEAT-005 no se suma a los registros de `docs/aprendizajes-m7.md`: la spec no la pide y consta en el PR #10 | Claude, por delegación | 2027-01-02 | 3 |

## Incidentes del proceso

- **Revisión rechazada en el bloque 1.** La verificación contra la spec pidió que las atribuciones dijeran que MIT
  no cubre la documentación. Se basó en una fila de este registro que atribuía esa decisión a Carina por error: Carina
  aprobó MIT para el código propio y no se pronunció sobre los documentos. Se corrigió la fila. También se sumaron dos atribuciones que faltaban.
- **Carpeta con escritura en la primera corrida real.** Los tests no podían verla, porque no usan Docker. La encontró
  una sonda dentro del contenedor, que el bloque 2 deja automatizada.
- **Rojo inválido en el bloque 2.** La primera corrida en rojo falló por un error del propio archivo de test, y DAW la
  aceptó igual. Se corrigió y se repitió antes de escribir producción. Es un límite de DAW, sin corregir.
- **Tests corregidos después del rojo del bloque 2.** El implementador corrigió dos reemplazos falsos de Docker, sin
  aflojar comprobaciones, así que `test-red-2.json` no corresponde a la versión final de los tests. El verificador
  repitió el rojo con los tests corregidos y el código anterior: los 14 fallaron.
- **Mejoras de las revisiones del bloque 2.** Las dos aprobaron. Se agregaron tests para la limpieza inicial, las
  opciones de inicio y la escritura de otros usuarios. Los del bucle entre estilos y las capacidades de archivo
  fallaron antes de corregir el script. El límite de construcción bajó de 420 a 300 segundos.
- **Limpieza incompleta en el bloque 2.** Al interrumpir la prueba quedó un contenedor sin borrar. Se agregó un test que
  falló primero, y ahora la limpieza corre aunque no se pueda mostrar el registro.
- **Revisión rechazada en el bloque 3.** La de calidad encontró que el test de versiones fallaría al reservar una
  versión futura en los hitos. Se corrigió después del rojo: ahora compara los archivos entre sí y exige que los hitos
  nombren esa versión. Las observaciones de redacción de las dos revisiones también se atendieron.
