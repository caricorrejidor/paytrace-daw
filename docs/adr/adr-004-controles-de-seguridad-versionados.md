# ADR-004: Controles de seguridad versionados en el repositorio

| Field | Value |
|-------|-------|
| Date | 2027-01-02 |
| Ticket | FEAT-005 |
| Status | Accepted |

## Context
La lección 13 del M7 pide automatizar el análisis del código con CodeQL y la búsqueda de secretos con
Gitleaks. Había que elegir dónde vive la configuración y cómo evitar los avisos sobre las huellas SHA-256 de
los recibos de DAW, que no son credenciales.

## Options considered

### Option 1: Configuración automática de GitHub y acción oficial de Gitleaks
- **Pros:** se activa sin archivos y GitHub la mantiene.
- **Cons:** la configuración queda fuera del historial y ningún test la controla; suma otra acción de terceros que recibe el token del workflow.

### Option 2: Workflow propio, con CodeQL por archivo y el binario de Gitleaks verificado
- **Pros:** cada cambio se ve en un Pull Request y lo controla un test; Gitleaks corre sin el token y su descarga se compara con una huella fija.
- **Cons:** la versión de Gitleaks se actualiza a mano, porque Dependabot no la conoce.

## Decision
Se eligió la segunda opción. También se decidió:

- **Analizar con CodeQL todo el Python y el JavaScript/TypeScript, también el de `.daw/`.** Son scripts que se
  ejecutan en este proyecto. Excluirlos evitaba avisos, pero ocultaba código ejecutable.
- **Exceptuar en Gitleaks solo huellas conocidas,** las tres de `frontend/src/api.ts` que hay en el historial, y
  solo en los recibos de tests de DAW. Lo pidió Carina. Exceptuar los archivos completos habría ocultado un secreto real dentro de ellos.
- **Revisar los commits de merge y los archivos marcados como binarios.** En dos ensayos, el recorrido habitual no
  vio un secreto agregado en un merge ni uno oculto con `.gitattributes`; con `--remerge-diff` y `--text`, sí.

## Consequences
- Archivos nuevos: `.github/workflows/seguridad.yml`, `.github/dependabot.yml` y `.gitleaks.toml`.
- Una huella nueva que se parezca a una credencial, también la de una versión nueva de `api.ts`, hace fallar el
  control y pide una decisión.
- CodeQL puede avisar sobre scripts de DAW que este proyecto no modifica. Cada aviso se evalúa por separado.
- CodeQL no analiza shell: los hooks de `.claude/` y `.daw/` quedaron sin cubrir. Gitleaks no revisa los mensajes
  de commit. GitHub apaga la corrida semanal tras 60 días sin actividad.
- El análisis de los propios workflows quedó fuera, porque la consigna
  pide Python y JavaScript/TypeScript.
