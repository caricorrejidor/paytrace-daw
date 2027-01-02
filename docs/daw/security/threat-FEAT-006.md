# Threat model FEAT-006: Distribuir PayTrace con Docker

| Field | Value |
|-------|-------|
| Ticket | FEAT-006 |
| Spec | docs/daw/specs/spec-FEAT-006.md |
| Tier | FEATURE |
| Date | 2027-01-02 |

## Components

| Component | Source in the spec |
|---|---|
| `Dockerfile` | Block 1 |
| `compose.yaml` | Block 1 |
| `scripts/probar_contenedor.py` | Block 2 |
| `.github/workflows/publicar.yml` | Block 2 |

## Trust boundaries

- Docker Hub, GHCR, PyPI y npm → construcción de la imagen: entran imágenes base y dependencias externas.
- Carpeta del proyecto → imagen: los archivos privados del equipo podrían quedar incluidos.
- Navegador del equipo → contenedor: los pedidos entran solo por `127.0.0.1:8000`.
- Autor de un Pull Request → ejecutor de GitHub: el control construye y ejecuta código propuesto por cualquiera.
- Ejecutor de GitHub → GHCR: `publicar.yml` escribe un paquete con el permiso temporal de GitHub.

## STRIDE analysis

### `Dockerfile`
- **Spoofing:** una imagen base con el mismo nombre y otro contenido; cada una se fija por SHA-256 (R-01).
- **Tampering:** las dependencias se instalan solo desde los lockfiles, que guardan la huella de cada paquete (R-01).
- **Repudiation:** cada cambio de la definición queda en el historial de Git.
- **Information Disclosure:** un `.env`, el historial o los registros de DAW podrían copiarse; `.dockerignore` admite una lista corta y el control compara el contenido final (R-02).
- **Denial of Service:** la construcción depende de registros externos; si no responden, la imagen ya construida sigue funcionando.
- **Elevation of Privilege:** el proceso corre con el usuario 10001, sin contraseña ni permisos sobre los archivos (R-03).

### `compose.yaml`
- **Spoofing:** la aplicación no identifica usuarios: todos los datos son simulados.
- **Tampering:** el sistema de archivos es de solo lectura, así que un proceso comprometido no puede cambiar la aplicación (R-03).
- **Repudiation:** Uvicorn escribe cada pedido en el registro del contenedor.
- **Information Disclosure:** publicar el puerto en todas las interfaces expondría la aplicación en la red; se publica solo en 127.0.0.1 (R-04).
- **Denial of Service:** solo el propio equipo llega al puerto; un exceso de pedidos lo provocaría quien lo usa.
- **Elevation of Privilege:** se quitan todas las capacidades y se impide obtener privilegios nuevos (R-03).

### `scripts/probar_contenedor.py`
- **Spoofing:** consulta `127.0.0.1:8000`; si otro programa ocupa el puerto, Docker falla y la prueba termina con error.
- **Tampering:** un Pull Request puede debilitar la prueba y dejarla en verde; sus tests exigen detectar cada problema y el cambio se ve en el diff (R-05).
- **Repudiation:** GitHub registra cada corrida, su commit y los problemas encontrados.
- **Information Disclosure:** el registro muestra rutas de archivos, no su contenido.
- **Denial of Service:** la espera tiene un límite de 60 segundos y el job, de 10 minutos.
- **Elevation of Privilege:** los comandos se arman con listas fijas, sin shell; el job solo tiene permiso de lectura y ningún secreto (R-05).

### `.github/workflows/publicar.yml`
- **Spoofing:** alguien podría publicar código no revisado como una versión; exige un tag `vX.Y.Z` igual a la versión del proyecto, y solo quien tiene permiso de escritura puede iniciarlo (R-06).
- **Tampering:** reemplazar una versión publicada cambiaría lo que otros descargan; si la versión ya existe o no se puede consultar, termina con error (R-06).
- **Repudiation:** GitHub registra quién lo inició y sobre qué tag.
- **Information Disclosure:** GitHub documenta de dos maneras la visibilidad inicial de un paquete, así que podría nacer público; el workflow exige que el paquete ya exista y no lo crea (R-07). El token entra por la entrada estándar y no se escribe en el registro.
- **Denial of Service:** no corre solo, y un grupo de concurrencia evita dos publicaciones a la vez.
- **Elevation of Privilege:** `packages: write` existe solo en este job, que no corre en Pull Requests (R-05).

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Código, licencias y operaciones simuladas | public | En la imagen, sin escritura permitida | HTTP dentro del equipo; HTTPS al descargar la imagen |
| Token temporal de GitHub | credentials | Lo cifra y administra GitHub; Docker lo guarda en el ejecutor, que se destruye al terminar | TLS |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Entra una imagen base o una dependencia alterada | T | L | H | Imágenes fijadas por SHA-256, lockfiles con huellas, `--ignore-scripts` y revisión semanal de Dependabot |
| R-02 | La imagen incluye credenciales, historial o registros | I | M | H | `.dockerignore` con lista permitida, copias explícitas en `Dockerfile` y comparación completa con la imagen base en `scripts/probar_contenedor.py` |
| R-03 | Un proceso comprometido obtiene más permisos | E | L | H | Usuario 10001, solo lectura, cero capacidades y `no-new-privileges`, comprobados en cada corrida |
| R-04 | La aplicación queda visible en la red | I | M | M | Puerto publicado solo en 127.0.0.1, comprobado en cada corrida |
| R-05 | El código de un tercero usa un permiso de escritura | E | M | H | `ci.yml` conserva `contents: read`, sin secretos; la publicación está en otro archivo, que no corre en Pull Requests |
| R-06 | Se publica o reemplaza una versión incorrecta | S | L | H | Tag igual a la versión del proyecto, prueba completa antes de publicar, y error si la versión existe o la consulta falla |
| R-07 | La imagen queda pública y no se puede volver atrás | I | L | M | El paquete se crea a mano, con autorización de Carina, y se comprueba que es privado antes de darle acceso al repositorio. El código ya es público y la imagen no contiene secretos |

## Supply chain

Se agregan tres imágenes oficiales: `python`, `node` y `ghcr.io/astral-sh/uv`. Las dos últimas solo se usan para construir.
No hay dependencias nuevas de Python ni de npm, ni acciones nuevas en los workflows.

## Availability

Si la aplicación deja de responder, el contenedor pasa a `unhealthy`. Compose no lo reinicia solo: es una herramienta local.
