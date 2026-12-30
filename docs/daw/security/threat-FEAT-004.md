# Threat model FEAT-004: Bandeja de investigación de transferencias

| Field | Value |
|-------|-------|
| Ticket | FEAT-004 |
| Spec | docs/daw/specs/spec-FEAT-004.md |
| Tier | FEATURE |
| Date | 2026-12-30 |

## Components

| Component | Source in the spec |
|---|---|
| `app/bandeja.py` y `GET /api/operaciones` | Block 1 |
| `frontend/src/bandeja.ts` y `frontend/src/componentes/ListaOperaciones.tsx` | Block 2, Block 3 |

## Trust boundaries

- Navegador → API local: `GET /api/operaciones` cruza por HTTP en 127.0.0.1, sin parámetros.
- API → pantalla: los textos del trace llegan al navegador y se muestran en la tabla y en los filtros.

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

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Operaciones y eventos simulados | public | Versionados en un repositorio público | HTTP en 127.0.0.1, sin salir del equipo |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Un texto del trace se interpreta como HTML | T | L | M | React escapa los textos en filas y opciones; la CSP existente bloquea scripts en línea |
| R-02 | La respuesta de la lista expone más de lo necesario | I | L | L | `ResumenOperacion` enumera sus campos; un test compara la respuesta completa |

## Supply chain

No se agregan dependencias.

## Availability

La aplicación corre en el equipo del analista, sin exposición a la red. Si el pedido de la bandeja
falla, la pantalla lo avisa y la búsqueda por ID sigue disponible.
