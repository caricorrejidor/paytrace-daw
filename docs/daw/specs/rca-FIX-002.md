# RCA FIX-002: documentación de cierre del M7 incompleta

| Campo | Valor |
|---|---|
| Ticket | FIX-002 |
| Tier | FIX |
| Fecha | 2027-01-01 |
| PRD relacionado | `PRD.md`. No trata la documentación del M7; no hay brecha que corregir |

## Contexto y problema

Los documentos del M7 que llegaron a `main` tienen tres faltantes:

1. **Cinco reflexiones sin completar.** En `docs/aprendizajes-m7.md`, las secciones L3, L5, L7, L9 y L11
   terminan en "**Reflexión de Carina:** pendiente.".
2. **Dos cierres sin registro en el repositorio.** En `main`, `daw/tickets/FEAT-003/state.json` y
   `daw/tickets/FEAT-004/state.json` siguen en `CLOSEOUT`. Los cierres constan solo en el registro local de
   DAW y en comentarios de los PR #6 y #7.
3. **Una mejora del CI anunciada, pero no anotada.** La sección L5 dice "Quedó anotado para otro ticket",
   pero `docs/mejoras-futuras.md` no la incluye.

### Causa raíz

- **Reflexiones:** las escribe Carina, y los PR #6 y #7 se integraron antes de que las entregara.
- **Cierres:** DAW deja de commitear sus registros después del gate `pr`. La transición a IDLE ocurre después
  del merge, así que no llega a `main`.
- **Mejora del CI:** la revisión de FEAT-003 la encontró y se escribió en el borrador de L5.
  `docs/mejoras-futuras.md` se creó después, en FEAT-004, sin recoger ese pendiente.

### Cadena de eventos

1. FEAT-003 crea `docs/aprendizajes-m7.md` con las reflexiones marcadas como pendientes.
2. El PR #6 se integra y DAW cierra FEAT-003 sin commitear el cierre.
3. FEAT-004 crea `docs/mejoras-futuras.md` con sus propios pendientes.
4. El PR #7 se integra y DAW cierra FEAT-004 sin commitear el cierre.
5. Carina entrega y aprueba las cinco reflexiones el 2027-01-01.

**Componente afectado:** documentación. La aplicación, los tests y el CI no cambian.

## Objetivos

- Completar los documentos del M7 con los textos de Carina, sin reescribirlos.
- Dejar en el repositorio una constancia de los dos cierres que remita a su evidencia publicada.
- Registrar la mejora del CI junto con los demás pendientes.

## Requerimientos funcionales

- FR-01: `docs/aprendizajes-m7.md` debe contener las cinco reflexiones aprobadas por Carina.
- FR-02: `docs/aprendizajes-m7.md` debe registrar los cierres de FEAT-003 y FEAT-004, con enlaces a su evidencia.
- FR-03: `docs/mejoras-futuras.md` debe registrar la mejora pendiente del CI.

## Requerimientos no funcionales

- NFR-01: Cantidad de archivos modificados fuera de `docs/aprendizajes-m7.md`, `docs/mejoras-futuras.md`, `CHANGELOG.md` y los registros propios de FIX-002: 0.

## Criterios de aceptación

- AC-01 (FR-01): THE archivo `docs/aprendizajes-m7.md` SHALL contener 5 reflexiones, una en cada sección L3, L5, L7, L9 y L11, con las mismas palabras y signos que los textos aprobados.
- AC-02 (FR-01): IF queda una marca "**Reflexión de Carina:** pendiente.", THEN THE control documental SHALL fallar e indicar la cantidad encontrada.
- AC-03 (FR-02): THE archivo `docs/aprendizajes-m7.md` SHALL indicar, para FEAT-003 y FEAT-004, la fecha de la transición a IDLE, el commit de merge, el enlace al CI de `main` y el enlace al comentario de cierre.
- AC-04 (FR-02): IF un enlace de cierre no responde o un dato difiere del registro local de DAW o de GitHub, THEN THE control documental SHALL fallar e indicar cuál.
- AC-05 (FR-03): THE archivo `docs/mejoras-futuras.md` SHALL contener una fila con origen FEAT-003 que describa que cambiar el script `test` de la pantalla deja el check en verde sin ejecutar los tests.

## Fuera de alcance

- Implementar la mejora del CI, A2, A9 o cualquier otra.
- Corregir a mano los `state.json` de FEAT-003 y FEAT-004, o cualquier registro de tickets anteriores.
- Cambios en la aplicación, los tests, el CI, `.daw/` o `AGENTS.md`.
- Otros documentos de cierre. Los de FEAT-001, FEAT-002 y FIX-001 no se tratan acá.

## Dependencias

- Textos de las reflexiones, entregados y aprobados por Carina.
- Comentarios de cierre publicados en los PR #6 y #7.
- Registro local de DAW, `.daw-journal.jsonl`, que Git ignora.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Alterar un texto de Carina al copiarlo | Se compara con el texto aprobado, ignorando solo los saltos de línea |
| Presentar un control técnico o una autorización como revisión humana | La sección de cierres aclara qué ejecutó la IA y qué autorizó Carina |
| Publicar datos personales del registro local | Se copian solo fechas, commits y enlaces ya publicados; se revisa el diff |
