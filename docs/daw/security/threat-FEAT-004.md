# Threat model FEAT-004: Bandeja de investigación de transferencias

| Field | Value |
|-------|-------|
| Ticket | FEAT-004 |
| Spec | docs/daw/specs/spec-FEAT-004.md |
| Tier | FEATURE |
| Date | 2026-12-31 |

## Components

| Component | Source in the spec |
|---|---|
| `app/bandeja.py` y `GET /api/operaciones` | Block 1 |
| `frontend/src/bandeja.ts` y `frontend/src/componentes/ListaOperaciones.tsx` | Block 2, Block 3 |
| `frontend/src/api.ts` | Block 2, Block 4 |

## Trust boundaries

- Navegador → API local: `GET /api/operaciones` cruza por HTTP en 127.0.0.1, sin parámetros.
- API → pantalla: los textos del trace llegan al navegador y se muestran en la tabla y en los filtros. Desde Block 4, `listarOperaciones` comprueba su formato al cruzar.

## STRIDE analysis

### `app/bandeja.py` y `GET /api/operaciones`
- **Spoofing:** no hay identidades: la aplicación es local, sin usuarios, como fija el alcance del PRD.
- **Tampering:** la ruta solo lee; `resumir` no modifica la operación, que es inmutable.
- **Repudiation:** consultar la bandeja no cambia nada, así que no hay una acción que registrar.
- **Information Disclosure:** la respuesta suma datos del trace que `GET /api/operacion` ya entregaba; todos son simulados (R-02).
- **Denial of Service:** cada pedido recorre los traces en memoria una vez; son cinco operaciones y no hay parámetros que aumenten el trabajo.
- **Elevation of Privilege:** no hay roles ni permisos que ampliar.

### `frontend/src/bandeja.ts` y `frontend/src/componentes/ListaOperaciones.tsx`
- **Spoofing:** la pantalla solo se comunica con su propio origen, por la política de seguridad de contenido existente.
- **Tampering:** un texto del trace con HTML podría alterar la página; React lo escapa y no se usa `dangerouslySetInnerHTML` (R-01). Los rótulos que `estilos.css` muestra con `attr(data-rotulo)` son textos fijos del código, no datos del trace.
- **Repudiation:** los filtros viven en la memoria de la página y no producen acciones sobre los datos.
- **Information Disclosure:** los filtros no se guardan en la URL ni en el navegador.
- **Denial of Service:** el filtro y el orden recorren una lista chica; el volumen que cambiaría esto está en `docs/adr/adr-003-filtrar-y-ordenar-en-la-pantalla.md`.
- **Elevation of Privilege:** el filtro no es un control de acceso: solo oculta filas que el analista puede ver.

### `frontend/src/api.ts`
- **Spoofing:** los pedidos usan rutas relativas, así que solo llegan al origen que sirvió la pantalla.
- **Tampering:** `listarOperaciones` rechaza una lista con otro formato antes de usarla (R-03). Un valor desconocido con formato válido se acepta y se muestra como texto (R-01).
- **Repudiation:** los pedidos solo leen; no hay acciones que registrar.
- **Information Disclosure:** ante una respuesta inválida se muestra el mensaje genérico, sin el contenido recibido ni el campo que falló.
- **Denial of Service:** una respuesta incompleta desmontaba la pantalla y dejaba sin uso también la búsqueda por ID; ahora es un error de carga (R-03). La comprobación recorre la lista una vez.
- **Elevation of Privilege:** la comprobación protege el funcionamiento de la pantalla; no es un control de acceso.

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Operaciones y eventos simulados | public | Versionados en un repositorio público | HTTP en 127.0.0.1, sin salir del equipo |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Un texto del trace se interpreta como HTML | T | L | M | React escapa los textos en filas y opciones; la CSP existente bloquea scripts en línea |
| R-02 | La respuesta de la lista expone más de lo necesario | I | L | L | `ResumenOperacion` enumera sus campos; un test compara la respuesta completa |
| R-03 | Una respuesta con otro formato deja la pantalla en blanco | D | L | M | `listarOperaciones` comprueba el formato y lanza un error que la pantalla ya sabe mostrar (Block 4) |

## Supply chain

No se agregan dependencias: la comprobación de Block 4 se escribe a mano.

## Availability

La aplicación corre en el equipo del analista, sin exposición a la red. Si el pedido de la bandeja
falla o su respuesta tiene otro formato, la pantalla lo avisa y la búsqueda por ID sigue disponible.

Límite conocido, anterior a este ticket y fuera de su alcance: las respuestas de `GET /api/operacion` y
`GET /api/diagnostico` se usan sin comprobar su formato. Está en `docs/mejoras-futuras.md`.
