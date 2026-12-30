# RCA FIX-001: licencias y atribuciones de terceros, y `.gitignore`

| Campo | Valor |
|---|---|
| Ticket | FIX-001 |
| Tier | FIX |
| Fecha | 2026-12-30 |
| PRD relacionado | `PRD.md`. No trata licencias; no hay brecha que corregir |

## Contexto y problema

La auditoría previa a una posible publicación encontró dos defectos:

1. **El repositorio redistribuye DAW 0.57.1 (`.daw/` y `.claude/`) sin su licencia.** DAW usa
   Apache-2.0, que exige entregar una copia de la licencia y, si el original trae un archivo
   `NOTICE`, conservar sus atribuciones. El original trae los dos; el repositorio, ninguno.
2. **`.gitignore` no excluye archivos de secretos.** `git check-ignore` confirma que `.env`,
   `.env.local`, `*.pem` y `*.key` se podrían versionar por error. Hoy no hay ninguno versionado.

IBM Plex ya incluye su licencia OFL 1.1 en `frontend/src/fuentes/`. Falta reunir las atribuciones de
terceros en un solo lugar.

### Causa raíz

- **Licencias:** el instalador de DAW en modo drop-in dejó el método y los adaptadores, pero no
  `LICENSE` ni `NOTICE`. El PR #1 revisó que los archivos coincidieran con el origen y no los
  términos de redistribución.
- **`.gitignore`:** cubre los archivos que generan las herramientas del proyecto. La aplicación no
  usa secretos, y el PR #3 dejó `.env` anotado como mejora futura.

### Cadena de eventos

1. El commit `2796239` instala DAW sin `LICENSE` ni `NOTICE`.
2. El commit `20c4118` agrega IBM Plex con su licencia, sin un índice de terceros.
3. El PR #3 anota la falta de `.env` en `.gitignore` como mejora futura.
4. La auditoría previa a la publicación detecta la falta de licencias de DAW.

**Componente afectado:** documentación legal y configuración de Git. La aplicación no cambia.

## Objetivos

- Cumplir las condiciones de redistribución de DAW y reunir las atribuciones de terceros.
- Reducir el riesgo de versionar secretos por error.

## Requerimientos funcionales

- FR-01: El repositorio debe incluir la licencia y el aviso originales de DAW, sin modificar.
- FR-02: El repositorio debe incluir un documento de atribuciones de DAW e IBM Plex.
- FR-03: `.gitignore` debe excluir archivos de secretos y permitir `.env.example`.

## Requerimientos no funcionales

- NFR-01: Cantidad de archivos modificados en `.daw/`, `.claude/`, `app/`, `frontend/`, `AGENTS.md` y los registros de FEAT-001 y FEAT-002: 0.

## Criterios de aceptación

- AC-01 (FR-01): THE repositorio SHALL contener en `licenses/daw/` los archivos `LICENSE` y `NOTICE`, idénticos byte a byte a los del commit `fdf8fcb931d1de0ad8b61b816af225f90489856a` de DAW.
- AC-02 (FR-02): THE archivo `THIRD_PARTY_NOTICES.md` SHALL indicar, para DAW e IBM Plex, el titular, la versión, el origen, la licencia, la ubicación en el repositorio y la ruta de su texto de licencia.
- AC-03 (FR-02): THE archivo `THIRD_PARTY_NOTICES.md` SHALL nombrar los 5 agentes de DAW cuyo encabezado adaptó el instalador.
- AC-04 (FR-03): IF existe un archivo `.env`, `.env.local`, `*.pem` o `*.key` en cualquier carpeta, THEN THE `.gitignore` SHALL excluirlo.
- AC-05 (FR-03): WHEN existe un archivo `.env.example` en cualquier carpeta, THE `.gitignore` SHALL permitir versionarlo.

## Fuera de alcance

- Licencia propia de PayTrace. Se decidirá al preparar el proyecto para el portfolio.
- Cambios en `AGENTS.md`.
- Reescribir el historial, borrar ramas o modificar registros y Pull Requests existentes.
- Cambiar la visibilidad del repositorio.

## Dependencias

- Archivos `LICENSE` y `NOTICE` del repositorio público `DiluxOne/dilux-agentic-workflow`.
- Datos de origen de IBM Plex, registrados en `docs/daw/specs/decisions-FEAT-002.md`.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Alterar el texto legal al copiarlo | Un test compara su SHA-256 con el del original |
| Escribir dentro de `.daw/` y que DAW avise de una diferencia | Los textos van en `licenses/daw/` |
| Que `.env.*` también excluya `.env.example` | Excepción explícita, con su test |
