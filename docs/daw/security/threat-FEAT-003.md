# Threat model FEAT-003: Integración continua en GitHub Actions

| Field | Value |
|-------|-------|
| Ticket | FEAT-003 |
| Spec | docs/daw/specs/spec-FEAT-003.md |
| Tier | FEATURE |
| Date | 2026-12-30 |

## Components

| Component | Source in the spec |
|---|---|
| `.github/workflows/ci.yml` | Block 3 |
| `scripts/pruebas.py` | Block 2 |
| `pyproject.toml` y `frontend/package.json` | Block 1 |

## Trust boundaries

- Autor de un Pull Request → ejecutor de GitHub: el repositorio es público, así que cualquiera puede proponer código que el CI ejecuta.
- Registros de paquetes y repositorios de acciones → ejecutor de GitHub: entran PyPI, npm y tres acciones externas.
- Ejecutor de GitHub → repositorio: el token del workflow permite leer el contenido.

## STRIDE analysis

### `.github/workflows/ci.yml`
- **Spoofing:** una etiqueta de versión movida podría hacer pasar otro código por una acción conocida; se fija el SHA (R-01).
- **Tampering:** una caché compartida permitiría contaminar corridas posteriores; no se usa ninguna. Un Pull Request puede modificar el propio workflow y quitar un control; el cambio se ve en el diff y `tests/test_ci.py` lo detecta mientras ese test siga presente (R-04).
- **Repudiation:** GitHub registra quién inició cada corrida, sobre qué commit y con qué resultado.
- **Information Disclosure:** no hay secretos configurados y `persist-credentials: false` evita dejar el token en el disco del ejecutor (R-02).
- **Denial of Service:** un test que no termina ocuparía el ejecutor; cada job se corta a los 10 minutos (R-05).
- **Elevation of Privilege:** `pull_request_target` daría permisos de escritura al código de un tercero; no se usa, y el token solo lee (R-02).

### `scripts/pruebas.py`
- **Spoofing:** no identifica actores ni autentica.
- **Tampering:** une dos reportes que generan las propias suites; un reporte viejo se borra antes de empezar.
- **Repudiation:** muestra la salida completa de cada suite, que queda en el registro de la corrida.
- **Information Disclosure:** solo imprime resultados de tests sobre datos simulados.
- **Denial of Service:** en el CI lo limita el tiempo máximo del job.
- **Elevation of Privilege:** un identificador de test podría inyectar opciones o comandos; se ejecuta sin shell y se rechaza el que empieza con `-` (R-03).

### `pyproject.toml` y `frontend/package.json`
- **Spoofing:** un paquete con nombre parecido podría suplantar al real; los nombres son los de los proyectos oficiales de Ruff y Oxlint.
- **Tampering:** un paquete alterado cambia su hash y la instalación desde el lockfile falla (R-01).
- **Repudiation:** cada cambio de versión queda en el historial de Git.
- **Information Disclosure:** las dependencias nuevas analizan archivos locales y no necesitan credenciales.
- **Denial of Service:** si un registro no responde, el check falla y se puede repetir; la aplicación no se ve afectada.
- **Elevation of Privilege:** los scripts de instalación de npm ejecutarían código de terceros; se desactivan con `--ignore-scripts` (R-01).

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Código, tests y operaciones simuladas | public | Versionados en un repositorio público | HTTPS |
| Token del workflow | credentials | Lo cifra y administra GitHub; no se guarda en el disco del ejecutor y vence al terminar el job | TLS |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Una acción o un paquete comprometido ejecuta código en el CI | S | L | H | Acciones fijadas por SHA, instalación desde lockfiles con hashes y `--ignore-scripts` en npm |
| R-02 | El código de un Pull Request ajeno usa el token para escribir en el repositorio | E | M | H | `permissions: contents: read`, sin `pull_request_target`, sin secretos y `persist-credentials: false` |
| R-03 | Un identificador de test inyecta opciones o comandos | E | L | M | Lista de argumentos sin shell y rechazo de los que empiezan con `-` |
| R-04 | Un Pull Request debilita el workflow o sus tests para obtener un verde | T | M | M | `tests/test_ci.py` detecta el cambio aislado; quitar también el test queda visible en el diff que revisa la usuaria |
| R-05 | Una corrida no termina y consume recursos | D | M | L | `timeout-minutes: 10` y cancelación de corridas viejas del mismo Pull Request |

## Supply chain

Se agregan dos dependencias de desarrollo, `ruff` y `oxlint`, y tres acciones: `actions/checkout`,
`actions/setup-node` y `astral-sh/setup-uv`. Ninguna se incluye en la aplicación. Las versiones quedan
fijadas en los lockfiles o por SHA. Su actualización automática se resuelve en la lección 13.

## Availability

La aplicación no depende del CI. Si GitHub Actions no está disponible, los mismos comandos se pueden
ejecutar en el equipo local, pero el Pull Request no muestra sus checks.
