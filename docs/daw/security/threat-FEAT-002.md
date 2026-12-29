# Threat model FEAT-002: Consultar y diagnosticar transferencias simuladas desde la web

| Field | Value |
|-------|-------|
| Ticket | FEAT-002 |
| Spec | docs/daw/specs/spec-FEAT-002.md |
| Tier | FEATURE |
| Date | 2026-12-28 |

## Components
| Component | Source in the spec |
|---|---|
| `app/almacenamiento.py` | Block 1 |
| `app/main.py` | Block 2 |
| `app/diagnostico.py` | Block 2 |
| `frontend/src/App.tsx` | Block 3 |

`app/dominio.py` suma dos campos, el enum `Emisor`, un tipo de evento y el formato del ID: no procesa entradas. Los componentes de
`frontend/src/componentes/` y `frontend/src/api.ts` se analizan con `App.tsx`.

## Trust boundaries
- Navegador → API: el parámetro `id` de `GET /api/operacion` y `GET /api/diagnostico` es la única entrada del analista.
- Archivo del repositorio → memoria: `app/datos/operaciones.json` se valida al iniciar.
- Registro de npm y PyPI → equipo del analista: la instalación descarga paquetes de terceros.

## STRIDE analysis
### `app/almacenamiento.py`
- **Spoofing:** no identifica a nadie; lee un único archivo con ruta fija en el código.
- **Tampering:** quien edite el JSON cambia lo que se ve. El archivo se versiona en git y la carga rechaza valores fuera de los enums, campos faltantes e IDs duplicados (R-02).
- **Repudiation:** los cambios de los datos quedan en el historial de git.
- **Information Disclosure:** los datos son simulados; el error de carga nombra solo el ID de la operación.
- **Denial of Service:** un archivo inválido impide iniciar, con un error explícito, en lugar de mostrar datos incorrectos.
- **Elevation of Privilege:** interpreta JSON como datos; no ejecuta contenido del archivo.

### `app/main.py`
- **Spoofing:** no hay login por alcance. Escucha solo en 127.0.0.1, así que otros equipos de la red no llegan (R-01).
- **Tampering:** solo hay rutas GET y ninguna modifica datos.
- **Repudiation:** Uvicorn registra cada pedido en la consola; no hay acciones que alguien pueda negar.
- **Information Disclosure:** los errores devuelven mensajes fijos, sin detalles internos. Sin CORS, otra página web no puede leer las respuestas de forma directa. Con DNS rebinding podría, pero solo obtendría datos simulados que ya son públicos en el repositorio. `StaticFiles` sirve solo `frontend/dist` y no sale de esa carpeta (R-03).
- **Denial of Service:** el ID se compara con un formato de 7 caracteres, sin retroceso de la expresión regular, y cada respuesta sale de memoria.
- **Elevation of Privilege:** el ID es solo la clave de un diccionario; no llega a comandos, consultas ni rutas de archivos.

### `app/diagnostico.py`
- **Spoofing:** `resolver_pedido` recibe una operación ya cargada; no maneja identidades.
- **Tampering:** las operaciones y los eventos son inmutables; `diagnosticar` no cambia.
- **Repudiation:** el resultado es determinista: el mismo trace da el mismo diagnóstico.
- **Information Disclosure:** los dos avisos son textos fijos.
- **Denial of Service:** recorre como máximo dos veces un trace de pocos eventos.
- **Elevation of Privilege:** función pura, sin acceso a archivos ni a red.

### `frontend/src/App.tsx`
- **Spoofing:** `frame-ancestors 'none'` impide mostrar la pantalla dentro de otro sitio.
- **Tampering:** React escapa los textos y no se usa `dangerouslySetInnerHTML`; los enlaces a la evidencia son siempre `#` más el ID del evento, así que no pueden abrir otra dirección ni ejecutar código; la CSP bloquea scripts de otro origen o escritos en la página (R-04).
- **Repudiation:** la pantalla no modifica datos.
- **Information Disclosure:** no guarda nada en el navegador, y la CSP limita las conexiones, los formularios y las fuentes al propio origen: abrir la pantalla no contacta a terceros.
- **Denial of Service:** una consulta nueva descarta la respuesta de la anterior; no hay reintentos automáticos.
- **Elevation of Privilege:** no hay roles; la pantalla solo llama a tres rutas de lectura.

## Data classification
| Data | Class | At rest | In transit |
|---|---|---|---|
| Operaciones, eventos y diagnósticos simulados | public | JSON versionado, sin datos personales | HTTP local, sin salir del equipo |
| ID buscado | public | no se guarda | HTTP local, sin salir del equipo |

## Risks and mitigations
| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Otro equipo de la red accede a la API sin login | S | L | L | Uvicorn escucha solo en 127.0.0.1 |
| R-02 | Se cargan datos reales o inválidos en el JSON | T | L | M | validación al iniciar, test que fija IDs, estados y traces, y revisión del JSON en el PR |
| R-03 | Un pedido lee archivos fuera de la pantalla | I | L | H | `StaticFiles` limitado a `frontend/dist`; el ID no forma rutas |
| R-04 | Un texto de los datos se ejecuta como código en la pantalla | T | L | M | escape de React y CSP `default-src 'self'` |
| R-05 | Un paquete de terceros comprometido se ejecuta al instalar | E | L | H | versiones fijas en `package-lock.json` y `uv.lock`, `npm ci --ignore-scripts` y auditoría en SAST |

## Supply chain
Dependencias nuevas de uso: FastAPI, Uvicorn, react y react-dom. De desarrollo: HTTPX y las del
frontend que enumera Block 3. Quedan fijas con sus hashes en `uv.lock` y `package-lock.json`. Los
scripts de instalación de npm no se ejecutan. La compilación sí ejecuta Vite y sus plugins: ese
riesgo queda cubierto por las versiones fijas y la auditoría (R-05).

Las tipografías IBM Plex se copian al repositorio, sin sumar paquetes: son seis archivos `.woff2`
idénticos a los de `@fontsource/ibm-plex-sans` y `@fontsource/ibm-plex-mono` 6.0.1, con su licencia.

## Availability
Uso local de una persona. Los datos son cinco operaciones en memoria y no hay servicios externos en
uso; internet hace falta solo para instalar.
