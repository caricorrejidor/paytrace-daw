# RCA FIX-003: falta el resumen del M7 y un índice de los hitos del curso

| Campo | Valor |
|---|---|
| Ticket | FIX-003 |
| Tier | FIX |
| Fecha | 2027-01-01 |
| Define loops | 1 |
| Loops since last human decision | 0 |
| PRD relacionado | `PRD.md`. No trata la documentación del curso; no hay brecha que corregir |

## Contexto y problema

La documentación del curso que está en `main` tiene tres faltantes:

1. **No hay un resumen que integre las lecciones.** `docs/aprendizajes-m7.md` documenta L3, L5, L7, L9 y L11
   por separado.
2. **No dice que L13 está pendiente.** La lección de seguridad forma parte de la consigna del M7, pero el
   documento no la nombra.
3. **No hay un índice de los módulos.** El trabajo del M1 al M7 está repartido en seis repositorios y nada
   indica qué commit corresponde a cada uno.

### Causa raíz

- **Resumen y L13:** cada sección se escribió con su ticket. Ninguno tuvo a cargo el documento completo, y
  FIX-002 se limitó a las reflexiones y los cierres.
- **Índice:** cada módulo empezó en un repositorio nuevo, sin tags. El único hito marcado es `v0.1.0`, del M6.

### Cadena de eventos

1. Del M1 al M5 se crea un repositorio por etapa, sin registrar qué commit se entregó.
2. El M6 se publica como `v0.1.0` en este repositorio.
3. FEAT-003 y FEAT-004 documentan las lecciones del M7 una por una.
4. FIX-002 completa las reflexiones y se integra en `a24cddc`, sin nombrar L13.

**Componente afectado:** documentación. La aplicación no cambia.

## Objetivos

- Reunir los aprendizajes del M7 con enlaces a su evidencia.
- Dejar escrito qué falta para completar el M7.
- Permitir ubicar el código de cada módulo sin inventar datos históricos.
- Detectar si un cambio posterior rompe esta documentación.

## Requerimientos funcionales

- FR-01: `docs/aprendizajes-m7.md` debe incluir un resumen de los ocho temas que pidió Carina.
- FR-02: `docs/aprendizajes-m7.md` debe conservar las cinco reflexiones sin cambios.
- FR-03: `docs/hitos-del-curso.md` debe indicar repositorio, commit, evidencia y certeza de cada módulo.
- FR-04: `docs/hitos-del-curso.md` debe describir la estrategia de versiones aprobada por Carina.
- FR-05: `tests/test_documentacion.py` debe comprobar el resumen, los hitos y los enlaces internos.

## Requerimientos no funcionales

- NFR-01: Cantidad de archivos modificados fuera de `docs/aprendizajes-m7.md`, `docs/hitos-del-curso.md`, `tests/test_documentacion.py`, `CHANGELOG.md` y los registros propios de FIX-003: 0.
- NFR-02: Cantidad de conexiones de red que hace `tests/test_documentacion.py`: 0.

## Criterios de aceptación

- AC-01 (FR-01): THE archivo `docs/aprendizajes-m7.md` SHALL contener un resumen con 8 temas, cada uno con al menos 1 enlace a su evidencia, e indicar que lo redactó la IA.
- AC-02 (FR-01): THE resumen SHALL indicar que L13 está pendiente.
- AC-03 (FR-02): IF una de las 5 reflexiones difiere en algún carácter de la versión del commit `a24cddc`, THEN THE control documental SHALL fallar e indicar la sección.
- AC-04 (FR-03): THE archivo `docs/hitos-del-curso.md` SHALL contener una fila por cada módulo del M1 al M7, y las de M3 y M4 SHALL decir "Pendiente de confirmación".
- AC-05 (FR-03): IF un commit citado no existe en su repositorio o un enlace externo no responde, THEN THE control documental SHALL fallar e indicar cuál.
- AC-06 (FR-04): THE archivo `docs/hitos-del-curso.md` SHALL describir `v0.1.0`, `curso-m7-base`, `curso-m7` y `v0.2.0`, e indicar cuáles todavía no existen.
- AC-07 (FR-05): IF falta el resumen, 1 de sus 8 temas o 1 de los hitos del M1 al M7, THEN THE archivo `tests/test_documentacion.py` SHALL fallar e indicar cuál.
- AC-08 (FR-05): IF un enlace interno de los dos documentos no lleva a un archivo o carpeta del repositorio, THEN THE archivo `tests/test_documentacion.py` SHALL fallar e indicar cuál.
- AC-09 (FR-05): IF un hito cita más de 1 commit posible y no dice "Pendiente de confirmación", THEN THE archivo `tests/test_documentacion.py` SHALL fallar e indicar cuál.
- AC-10 (FR-05): WHEN se agregan temas al resumen o módulos posteriores al M7, THE archivo `tests/test_documentacion.py` SHALL seguir pasando.

## Fuera de alcance

- Implementar L13, Docker, A2, A9 o cualquier otra mejora.
- Crear o mover tags, publicar releases o modificar `v0.1.0`.
- Cambiar los repositorios de módulos anteriores.
- Cambiar la aplicación, los tests que ya existen, el workflow del CI, `.daw/` o `AGENTS.md`.
- Comprobar enlaces externos desde los tests. Lo hace una sola vez el control documental.

## Dependencias

- Commits publicados en los repositorios de los módulos anteriores.
- Commit `a24cddc`, como referencia de las reflexiones aprobadas.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Afirmar qué se entregó sin evidencia | Cada fila indica su certeza; M3 y M4 quedan pendientes |
| Confundir el resumen de la IA con una reflexión de Carina | El resumen indica quién lo redactó |
| Alterar una reflexión al editar el archivo | Comparación exacta contra `a24cddc` |
| Un test demasiado rígido, que impida ampliar los documentos | Comprueba lo mínimo; un test agrega un tema y el M8 |
| Presentar como existente un tag que no se creó | La tabla de versiones indica el estado de cada uno |
