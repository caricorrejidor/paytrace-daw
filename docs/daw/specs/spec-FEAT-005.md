# Spec FEAT-005: Seguridad del repositorio

**OpenSpec change:** openspec/changes/feat-005-seguridad-repositorio

| Field | Value |
|-------|-------|
| Ticket | FEAT-005 |
| Tier | FEATURE |
| Date | 2027-01-02 |
| Spec loops | 3 |
| Loops since last human decision | 0 |

## Summary
Un workflow nuevo, `seguridad.yml`, con tres checks: Gitleaks sobre todo el historial y CodeQL para dos
lenguajes. Un archivo de Dependabot para tres ecosistemas. Seis cambios en la configuración de GitHub,
autorizados por Carina. La documentación de L13. El código de `app/` y `frontend/` no cambia. Las
alternativas descartadas están en `docs/adr/adr-004-controles-de-seguridad-versionados.md`.

## Coverage: change → blocks
| Requirement | Covered by |
|---|---|
| FR-01 | Block 3: configuración de GitHub, prueba de bloqueo y su evidencia |
| FR-02 | Block 1 |
| FR-03 | Block 1 |
| FR-04 | Block 2, y la configuración de GitHub de Block 3 |
| FR-05 | Block 3: lista de checks obligatorios. La regla se cambia en CLOSEOUT |
| FR-06 | Block 3 |
| NFR-01 | Block 1. Strategy: `contents: read`, `security-events: write` solo en CodeQL, acciones por SHA, binario con SHA-256 fijo y ningún secreto |
| NFR-02 | Block 1. Strategy: `ci.yml` y `tests/test_ci.py` no se modifican; `scripts/pruebas.py` controla el 80 % |

AC-01, AC-02, AC-05, AC-06 y AC-07 dependen de GitHub y ningún test usa la red. Los tests controlan los
archivos y la evidencia escrita; el estado real se consulta con la API y se guarda en el informe. Lo que solo
existe con el Pull Request abierto se informa en VERIFY como pendiente de observar y se registra en CLOSEOUT en un
comentario del Pull Request, igual que en FEAT-003. Los documentos no dicen antes de tiempo que eso ya ocurrió.

El impacto y la arquitectura los revisaron dos agentes que no escribieron la spec. Sus 9 y 15 hallazgos están incorporados.

**Decisiones de Carina, 2027-01-02.** Gitleaks exceptúa solo las tres huellas conocidas, en sus rutas; no un formato. Autorizó la
tercera vuelta de esta spec, sin modificar los controles de DAW, y pidió registrar dos mejoras pendientes sin implementarlas.

## Dependencies between blocks
Block 3 documenta lo que crean Block 1 y Block 2, y usa los nombres de los checks de Block 1. Block 2 comparte
`tests/test_seguridad.py` con Block 1. Orden: 1, 2, 3.

## Block 1 — Secretos y análisis del código

**Files**
- `.github/workflows/seguridad.yml` (new) — los tres checks
- `.gitleaks.toml` (new) — reglas por defecto y una sola excepción
- `tests/test_seguridad.py` (new) — tests de este bloque y de Block 2

**Logic**
Implements FR-02, FR-03, NFR-01 y NFR-02.
- Disparadores: `pull_request`, `push` a `main` y `schedule` semanal, los lunes. Sin `pull_request_target`.
- `permissions: contents: read` para todo el workflow. `concurrency` igual que en `ci.yml`, con otro prefijo.
- Todos los jobs: `ubuntu-24.04`, `timeout-minutes: 10` y `persist-credentials: false`. El job `secretos` usa además
  `fetch-depth: 0`: sin eso se descarga un solo commit y la búsqueda da verde sin revisar el historial.

| Job | Nombre del check | Qué hace |
|---|---|---|
| `secretos` | Secretos | Descarga, autoprueba y búsqueda de Gitleaks |
| `codeql`, con dos lenguajes | CodeQL (Python) y CodeQL (JavaScript/TypeScript), escritos completos en la matriz | Analiza y publica los resultados |

- Gitleaks 8.30.1, `linux_x64`, desde la página oficial de versiones. Antes de extraerlo se compara con el SHA-256
  `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`, que publican el archivo de checksums y la API de GitHub.
- Búsqueda: `gitleaks git` con `--log-opts="--all --full-history --remerge-diff --text"`, para incluir todas las ramas, lo
  que se agrega en un commit de merge y los archivos que un `.gitattributes` marque como binarios; `--redact`; y `--ignore-gitleaks-allow`, para que un comentario no anule un aviso.
- Autoprueba, antes de la búsqueda, en un repositorio temporal. Una corrida por fila, con la misma configuración y las mismas
  opciones que la búsqueda real, limitada al último commit. Los valores se calculan en la corrida desde un texto fijo: son
  siempre iguales, para que el check no falle por azar, y no están escritos en el repositorio:

| Línea agregada | Archivo | Se espera |
|---|---|---|
| Huella conocida de `frontend/src/api.ts` | Recibo de tests de DAW | Sin aviso |
| La misma huella | `app/config.json` | Aviso |
| Otra huella con la clave `frontend/src/api.ts` | El mismo recibo | Aviso |
| 64 caracteres hexadecimales con otra clave | El mismo recibo | Aviso |
| Token ficticio con otra clave | El mismo recibo | Aviso |
| Token ficticio con la clave `frontend/src/api.ts` | El mismo recibo | Aviso |
| Token ficticio | `app/config.py` | Aviso |
| Token ficticio agregado en un commit de merge | `app/otro.py` | Aviso |

- Gitleaks termina con 7 si encuentra algo. Así un error propio, que termina con 1, no se confunde con una detección.
- `.gitleaks.toml`: extiende las reglas por defecto. Exceptúa, solo para `generic-api-key`, la línea completa
  `"frontend/src/api.ts": "<huella>"` con las tres huellas que existen en el historial, escritas completas, en `daw/tickets/<ID>/receipts/test-coverage.json` y
  `test-green-<N>.json`. Las dos condiciones se exigen juntas. Una versión nueva de `api.ts`
  hace fallar el check hasta sumar su huella. `.gitleaksignore` anularía avisos, así que el test falla si existe.
- CodeQL: `github/codeql-action` v4.39.7 (`536ab0cf61cdc964bbc218ac93b5274e7c297b2c`), lenguajes `python` y
  `javascript-typescript`, `build-mode: none` y las consultas por defecto. Sin `paths-ignore`: también se analiza el Python de `.daw/`. CodeQL no analiza
  shell, así que los hooks de `.claude/` quedan sin cubrir; se documenta como limitación.
- El job `codeql` declara `contents: read` y `security-events: write`: los permisos de un job reemplazan a los del workflow. No se ejecuta código del proyecto en ese job.
- Los tests comparan los dos archivos completos con lo esperado, sin comentarios, como `tests/test_ci.py`. El SHA de las
  acciones se normaliza, para admitir las actualizaciones de Dependabot; el SHA-256 de Gitleaks se compara literal. Cada uno
  comprueba el archivo real y una copia alterada. No se agrega un lector de YAML.

**Error handling**
- Check, lenguaje o disparador faltante — el test falla y muestra la diferencia.
- Acción sin SHA de 40 caracteres — el test la rechaza.
- Permiso o secreto no autorizado, en el workflow o en un job — el test lo rechaza.
- Descarga de Gitleaks con otro contenido, o comprobación faltante — el job termina con error antes de extraer; el test exige el paso.
- Secreto sin detectar en la autoprueba, o búsqueda recortada — el check "Secretos" falla; el test rechaza una copia sin esos pasos.
- Excepción de Gitleaks más amplia que la conocida, o un `.gitleaksignore` — el test la rechaza.
- Carpeta excluida del análisis de CodeQL — el test la rechaza.

**Required tests**
- [ ] `tests/test_seguridad.py::test_check_de_seguridad_faltante` — error si falta un nombre, un lenguaje o un disparador; valida AC-03 y AC-05
- [ ] `tests/test_seguridad.py::test_accion_de_seguridad_sin_sha_rechazada` — error si una acción usa una etiqueta; valida AC-09
- [ ] `tests/test_seguridad.py::test_permiso_de_seguridad_no_autorizado` — error con otro permiso de escritura o un secreto; valida AC-09
- [ ] `tests/test_seguridad.py::test_gitleaks_sin_huella_comprobada_rechazado` — error si falta comparar la descarga; valida AC-09
- [ ] `tests/test_seguridad.py::test_busqueda_de_secretos_recortada_rechazada` — error sin la autoprueba, sin `fetch-depth: 0`, con menos opciones o con el valor visible; valida AC-04
- [ ] `tests/test_seguridad.py::test_excepcion_de_gitleaks_amplia_rechazada` — error si la excepción suma rutas, reglas o valores, o si existe `.gitleaksignore`; valida AC-03 y AC-04
- [ ] `tests/test_seguridad.py::test_codigo_excluido_de_codeql_rechazado` — error si una carpeta se excluye del análisis; valida AC-05

**Completion criterion**
Los siete tests pasan. Los pasos del job `secretos`, extraídos del archivo y corridos en el equipo local, terminan
en 0, con 0 hallazgos en todas las ramas y cada fila de la autoprueba con su resultado esperado. `ci.yml` no cambia (AC-10).

## Block 2 — Actualización de dependencias

**Files**
- `.github/dependabot.yml` (new) — los tres ecosistemas

**Logic**
Implements FR-04.
- `uv` en `/`, `npm` en `/frontend` y `github-actions` en `/`. Revisión `weekly`.
- Por ecosistema: un grupo con las versiones menores y de corrección, las mayores por separado, `open-pull-requests-limit: 3`
  y `cooldown` de 7 días. Las correcciones de seguridad no esperan: `cooldown` no se aplica a ellas.
- Prefijo de commit: `⬆️ chore(deps)`.
- Además se corren `pip-audit` sobre `uv.lock` y `npm audit` sobre `package-lock.json`. El resultado va al informe de SAST.
- Los tests están en `tests/test_seguridad.py`, declarado en Block 1.

**Error handling**
- Ecosistema faltante o con la carpeta equivocada — el test falla y muestra la diferencia.
- Revisión con otra frecuencia, o sin límite ni espera — el test la rechaza.

**Required tests**
- [ ] `tests/test_seguridad.py::test_ecosistema_de_dependabot_faltante` — error si falta uno de los tres ecosistemas o cambia su carpeta; valida AC-06
- [ ] `tests/test_seguridad.py::test_revision_de_dependabot_no_semanal_rechazada` — error con otra frecuencia, sin límite o sin espera; valida AC-06

**Completion criterion**
Los dos tests pasan y GitHub muestra los tres ecosistemas sin errores después del merge.

## Block 3 — Configuración de GitHub y documentación

**Files**
- `docs/aprendizajes-m7.md` (modified) — sección L13 y resumen integrador
- `docs/hitos-del-curso.md` (modified) — estado de `curso-m7-base` y del M7
- `AGENTS.md` (modified) — los controles de seguridad en Testing
- `README.md` (modified) — los ocho controles de cada Pull Request
- `docs/mejoras-futuras.md` (modified) — las dos mejoras pendientes que pidió Carina
- `tests/test_documentacion.py` (modified) — tests de este bloque

**Logic**
Implements FR-01, FR-04, FR-05 y FR-06.
- Configuración, con la anterior guardada en `.daw-work/config-github-antes-FEAT-005/` y cada cambio consultado después con la API:

| Cambio | Cuándo |
|---|---|
| Secret Scanning y Push Protection | En este bloque, antes de la prueba de bloqueo |
| Alertas y correcciones de seguridad de Dependabot | En este bloque |
| Exigir acciones fijadas por SHA | En este bloque; todas las actuales ya cumplen |
| Checks obligatorios nuevos y alertas altas o críticas de CodeQL en la regla de `main` | En CLOSEOUT, cuando estén en verde en el Pull Request. Se conservan los cinco actuales |

- Los tres checks nuevos se exigen con `integration_id: 15368`, GitHub Actions, como los actuales. El check de CodeQL queda
  en verde aunque haya alertas: lo que bloquea es la regla `code_scanning`, con la herramienta CodeQL y el umbral `high_or_higher`.
  Antes de activarla se consultan las alertas del Pull Request. Si queda esperando un análisis de `main`, se informa a Carina

- Prueba de bloqueo: un clon temporal, un commit con un token clásico de GitHub (`ghp_`), aleatorio y con su suma de control correcta, y un push a una rama de prueba.
  Sin la opción de saltear el bloqueo. Se consulta que la rama no exista. La evidencia se guarda con el valor oculto y
  el clon se borra. Si GitHub acepta el push, el trabajo se detiene y se consulta a Carina.
- Sección L13: predicción textual, configuración antes y después de este bloque, evidencia, limitaciones, mini-review técnico y
  reflexión de Carina. Lo que falta observar en el Pull Request queda dicho como tal. Limitaciones: shell sin analizar, mensajes de
  commit sin revisar, Gitleaks se actualiza a mano y GitHub apaga la corrida semanal tras 60 días sin actividad. La reflexión
  se pide con la evidencia disponible y se copia textual.
- El resumen integrador suma L13 a las lecciones que abarca, deja de informarla como pendiente y actualiza sus temas 3 y 6.
  La sección L7 no se reescribe: es el registro de esa lección.
- `docs/hitos-del-curso.md`: `curso-m7-base` pasa a publicado, con el enlace a su release. `curso-m7` sigue reservado.
- Mejoras pendientes, sin implementar: el falso positivo de F-SPEC-08 con un cuadro documental, y cómo gestionar las huellas
  legítimas de los recibos de DAW sin debilitar Gitleaks.
- El README separa los checks que se pueden correr en el equipo de los que corren en GitHub, nombra los dos workflows y lista los
  ocho nombres. El test los compara con los dos workflows: un nombre distinto dejaría
  la regla de `main` esperando un check que nunca llega.

**Error handling**
- Sección L13, predicción, reflexión o evidencia faltante — el test nombra lo que falta.
- `curso-m7-base` informado como no publicado, o sin enlace a su release — el test lo rechaza.
- Resultado de la prueba de bloqueo faltante, o con un token visible — el test lo rechaza. El token de ejemplo del test se arma al correr.
- Nombre de un check faltante en el README — el test lo nombra.

**Required tests**
- [ ] `tests/test_documentacion.py::test_seccion_l13_incompleta_rechazada` — error si falta la predicción, la evidencia, el mini-review o la reflexión; valida AC-08
- [ ] `tests/test_documentacion.py::test_tag_publicado_sin_release_rechazado` — error si `curso-m7-base` no figura publicado con su enlace; valida AC-08
- [ ] `tests/test_documentacion.py::test_evidencia_de_bloqueo_faltante_rechazada` — error si falta el rechazo de GitHub, el estado de la protección o se ve un token; valida AC-01 y AC-02
- [ ] `tests/test_documentacion.py::test_check_obligatorio_faltante_en_el_readme` — error si el README no nombra uno de los ocho checks; valida AC-07 y AC-10

**Completion criterion**
Los cuatro tests pasan, la API informa activos los cinco ajustes de este bloque y la rama de prueba no existe en GitHub.

## Final verification
- `uv run --locked python scripts/pruebas.py`, los dos linters, los tipos y la compilación terminan en 0, con 80 % o más de cobertura.
- `.github/workflows/ci.yml`, `tests/test_ci.py`, `app/`, `frontend/`, `.daw/` y `.claude/` no cambian.
- En el Pull Request, los ocho checks terminan en verde y la regla de `main` los exige. El merge queda a la espera de Carina.
- `CHANGELOG.md` se actualiza en CLOSEOUT.
- Reversión: restaurar los valores guardados con la API y revertir los commits. No hay datos para migrar.
