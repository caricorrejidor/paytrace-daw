# Threat model FIX-001: licencias y atribuciones de terceros, y `.gitignore`

| Field | Value |
|-------|-------|
| Ticket | FIX-001 |
| Spec | docs/daw/specs/fix-FIX-001.md |
| Tier | FIX |
| Date | 2026-12-30 |

## Components

| Component | Source in the spec |
|---|---|
| `.gitignore` | Paso 4 |
| `licenses/daw/LICENSE` | Paso 2 |
| `licenses/daw/NOTICE` | Paso 2 |
| `THIRD_PARTY_NOTICES.md` | Paso 3 |
| `tests/test_licencias.py` | Paso 1 |

## Trust boundaries

- Repositorio público de DAW → este repositorio: entran `LICENSE` y `NOTICE`.
- Computadora de desarrollo → GitHub: `.gitignore` decide qué archivos sin versionar se ofrecen para subir.

## STRIDE analysis

### `.gitignore`
- **Spoofing:** no identifica actores ni autentica.
- **Tampering:** un cambio posterior podría quitar los patrones; `test_secretos_ignorados` lo detecta.
- **Repudiation:** cada cambio queda en el historial de Git.
- **Information Disclosure:** es el riesgo que se corrige: subir `.env` o una clave por error (R-01). No protege un secreto guardado con otro nombre ni uno agregado con `git add -f` (R-02).
- **Denial of Service:** un patrón demasiado amplio ocultaría archivos necesarios; los patrones son específicos y `.env.example` tiene su test.
- **Elevation of Privilege:** no otorga permisos.

### `licenses/daw/LICENSE`
- **Spoofing:** el texto se toma del repositorio oficial, fijado a un commit (R-03).
- **Tampering:** una alteración cambia el SHA-256 y falla `test_texto_legal_faltante_o_alterado`.
- **Repudiation:** el commit de origen queda citado en `THIRD_PARTY_NOTICES.md`.
- **Information Disclosure:** es un texto público.
- **Denial of Service:** archivo estático que la aplicación no lee.
- **Elevation of Privilege:** no es ejecutable.

### `licenses/daw/NOTICE`
- **Spoofing:** mismo origen fijado que la licencia (R-03).
- **Tampering:** lo detecta el mismo test de SHA-256.
- **Repudiation:** el commit de origen queda citado.
- **Information Disclosure:** contiene el nombre del autor de DAW, que el autor ya publicó para ser atribuido.
- **Denial of Service:** archivo estático que la aplicación no lee.
- **Elevation of Privilege:** no es ejecutable.

### `THIRD_PARTY_NOTICES.md`
- **Spoofing:** una atribución equivocada nombraría a otro titular; los datos salen de los textos de licencia incluidos.
- **Tampering:** los tests comprueban los campos y que las rutas citadas existan.
- **Repudiation:** cada cambio queda en el historial de Git.
- **Information Disclosure:** no incluye correos ni rutas locales, solo datos públicos de los terceros.
- **Denial of Service:** documento que la aplicación no lee.
- **Elevation of Privilege:** no es ejecutable.

### `tests/test_licencias.py`
- **Spoofing:** no identifica actores.
- **Tampering:** trabaja sobre una copia temporal y no escribe en el proyecto.
- **Repudiation:** el resultado queda en el reporte de tests.
- **Information Disclosure:** usa nombres de archivo, sin secretos ni valores de ejemplo.
- **Denial of Service:** ejecuta pocos comandos locales de Git, sin red.
- **Elevation of Privilege:** invoca `git` con argumentos fijos, sin pasar por una shell.

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Textos de licencia y atribuciones | public | Versionados en Git | HTTPS hacia GitHub |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Subir por error un `.env` o una clave privada | I | M | H | Patrones nuevos en `.gitignore`, comprobados por `test_secretos_ignorados` |
| R-02 | Un secreto con otro nombre, o agregado a la fuerza, evita `.gitignore` | I | L | M | Repetir Gitleaks sobre el historial y los archivos antes de publicar |
| R-03 | Copiar un texto legal alterado o de otra versión | T | L | M | Origen fijado a un commit y comparación de SHA-256 en un test |

## Supply chain

No se agregan dependencias. `LICENSE` y `NOTICE` son textos, no código, y se toman del mismo commit de
DAW que ya está instalado.

## Availability

La aplicación no lee ninguno de estos archivos, así que no hay vectores de denegación de servicio.
