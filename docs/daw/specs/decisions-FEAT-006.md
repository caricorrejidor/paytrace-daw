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

## Incidentes del proceso

- **Revisión rechazada en el bloque 1.** La verificación contra la spec pidió que las atribuciones dijeran que MIT
  no cubre la documentación. Se basó en una fila de este registro que atribuía esa decisión a Carina por error: Carina
  aprobó MIT para el código propio y no se pronunció sobre los documentos. Se corrigió la fila. También se sumaron dos atribuciones que faltaban.
- **Carpeta con escritura en la primera corrida real.** Los tests no podían verla, porque no usan Docker. La encontró
  una sonda dentro del contenedor, que el bloque 2 deja automatizada.
