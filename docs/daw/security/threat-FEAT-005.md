# Threat model FEAT-005: Seguridad del repositorio

| Field | Value |
|-------|-------|
| Ticket | FEAT-005 |
| Spec | docs/daw/specs/spec-FEAT-005.md |
| Tier | FEATURE |
| Date | 2027-01-02 |

## Components

| Component | Source in the spec |
|---|---|
| `.github/workflows/seguridad.yml` | Block 1 |
| `.gitleaks.toml` | Block 1 |
| `.github/dependabot.yml` | Block 2 |
| `docs/aprendizajes-m7.md` | Block 3 |

## Trust boundaries

- Autor de un Pull Request → ejecutor de GitHub: el repositorio es público, así que cualquiera puede proponer código y cambios en los propios controles.
- Página de versiones de Gitleaks y repositorios de acciones → ejecutor de GitHub: entran un binario y acciones externas.
- Ejecutor de GitHub → repositorio: el token lee el contenido y, solo en CodeQL, publica resultados.
- Dependabot → repositorio: abre Pull Requests con versiones de PyPI, npm y GitHub.
- Equipo de Carina → GitHub: los commits cruzan Push Protection antes de quedar publicados.

## STRIDE analysis

### `.github/workflows/seguridad.yml`
- **Spoofing:** un binario o una acción con el nombre correcto y otro contenido; se comparan el SHA-256 de Gitleaks y el SHA de cada acción (R-01).
- **Tampering:** un Pull Request puede quitar un control o agregar una exclusión; `tests/test_seguridad.py` compara el workflow completo y el diff lo muestra (R-02).
- **Repudiation:** GitHub registra quién inició cada corrida, sobre qué commit y con qué resultado.
- **Information Disclosure:** el registro público mostraría un secreto encontrado; Gitleaks corre con `--redact` y los valores de la autoprueba son ficticios (R-03).
- **Denial of Service:** un análisis que no termina ocuparía el ejecutor; cada job se corta a los 10 minutos.
- **Elevation of Privilege:** el código de un tercero podría usar el token para escribir; no se usa `pull_request_target`, y el único permiso de escritura es `security-events`, limitado al job de CodeQL, que no ejecuta código del proyecto (R-04). El check de CodeQL no falla por sus alertas: bloquea la regla de `main` (R-02).

### `.gitleaks.toml`
- **Spoofing:** no identifica actores.
- **Tampering:** ampliar la excepción ocultaría secretos; el test compara el archivo completo y la autoprueba exige detectar otros valores en el mismo recibo (R-02).
- **Repudiation:** cada cambio queda en el historial de Git.
- **Information Disclosure:** solo se exceptúan tres huellas públicas de un archivo público, escritas completas; cualquier otro valor se detecta (R-05).
- **Denial of Service:** la expresión está anclada al comienzo y al final de la línea, sin repeticiones anidadas.
- **Elevation of Privilege:** es un archivo de datos: no ejecuta comandos.

### `.github/dependabot.yml`
- **Spoofing:** una versión publicada por un atacante parecería legítima; se esperan 7 días antes de proponerla y siempre pasa por un Pull Request (R-06).
- **Tampering:** nada se integra solo: cada propuesta debe pasar los controles obligatorios.
- **Repudiation:** los Pull Requests de Dependabot llevan su autoría.
- **Information Disclosure:** no usa registros privados ni secretos.
- **Denial of Service:** muchas propuestas taparían el trabajo; se agrupan y hay un límite por ecosistema.
- **Elevation of Privilege:** en los workflows que dispara Dependabot, el token es de solo lectura por defecto; en CodeQL puede publicar resultados. No recibe secretos de Actions, y no hay ninguno configurado.

### `docs/aprendizajes-m7.md`
- **Spoofing:** una reflexión escrita por la IA podría pasar por una de Carina; se copia textual y se atribuye.
- **Tampering:** los cambios se ven en el diff.
- **Repudiation:** se indica qué hizo la IA y qué decidió Carina.
- **Information Disclosure:** la evidencia del bloqueo podría incluir el token de prueba; se guarda con el valor oculto (R-03).
- **Denial of Service:** un documento no afecta la disponibilidad.
- **Elevation of Privilege:** no otorga permisos.

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Código, documentos y huellas de archivos | public | Versionados en un repositorio público | HTTPS |
| Token del workflow | credentials | Lo cifra y administra GitHub; no se guarda en el disco del ejecutor y vence al terminar el job | TLS |
| Token ficticio de la prueba de bloqueo | public | Solo en una carpeta temporal, que se borra al terminar; nunca lo emitió un proveedor | TLS |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Un componente externo comprometido corre en los controles | S | L | H | Acciones por SHA, exigidas también por GitHub, y binario de Gitleaks con SHA-256 fijo |
| R-02 | Un cambio debilita un control y este sigue en verde | T | M | H | Comparación completa en `tests/test_seguridad.py`, autoprueba de detección en cada corrida y controles obligatorios en `main` |
| R-03 | Un secreto queda escrito en un registro o documento público | I | L | H | `--redact`, valores ficticios y evidencia con el valor oculto |
| R-04 | El código de un tercero escribe en el repositorio | E | M | H | `contents: read`, `security-events: write` solo en CodeQL, sin secretos ni `pull_request_target` |
| R-05 | Un secreto pasa sin aviso por la excepción, un `.gitleaksignore`, un `.gitattributes` o un merge | I | L | H | Excepción limitada a tres valores, una clave y los recibos de tests; el test rechaza `.gitleaksignore`; la búsqueda usa `--text` y `--remerge-diff` |
| R-06 | Se adopta una versión maliciosa de una dependencia | S | L | H | Espera de 7 días, Pull Request con los ocho controles e instalación desde lockfiles |
| R-07 | La prueba de bloqueo publica el token ficticio | I | L | L | El token no da acceso a nada; si GitHub no lo bloquea, el trabajo se detiene y Carina decide |
| R-08 | Un control obligatorio que nunca informa deja trabado `main` | D | M | M | Se exige después de verlo en verde, y la configuración anterior queda guardada para revertirla |

## Supply chain

Se agregan `github/codeql-action` v4.39.7, fijada por SHA, y Gitleaks 8.30.1, verificado con el SHA-256 que
publica el proyecto. No hay dependencias nuevas en la aplicación ni en sus lockfiles. Dependabot actualiza la
acción; Gitleaks se actualiza a mano.

## Availability

La aplicación no depende de estos controles. Si GitHub no está disponible, no se puede integrar, pero el
código sigue funcionando y Gitleaks se puede correr en el equipo local.
