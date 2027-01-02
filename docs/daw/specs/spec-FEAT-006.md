# Spec FEAT-006: Distribuir PayTrace con Docker y licencia MIT

**OpenSpec change:** openspec/changes/feat-006-distribucion-docker

| Field | Value |
|-------|-------|
| Ticket | FEAT-006 |
| Tier | FEATURE |
| Date | 2027-01-02 |
| Spec loops | 1 |
| Loops since last human decision | 1 |

## Summary
Un `Dockerfile` por etapas y un `compose.yaml` inician PayTrace. Un script de Python construye la imagen, la inicia y la
comprueba; lo usan un check nuevo de `ci.yml` y un workflow manual de publicación. Se agregan la licencia MIT, la documentación
y la versión 0.2.0. `app/` y `frontend/src/` no cambian. Las alternativas están en `docs/adr/adr-005-imagen-minima-con-prueba-propia.md`.

## Coverage: change → blocks
| Requirement | Covered by |
|---|---|
| FR-01 | Block 1, y Block 2 lo comprueba en ejecución |
| FR-02 | Block 1, y Block 2 lo comprueba en ejecución |
| FR-03 | Block 2. La regla de `main` se cambia en CLOSEOUT |
| FR-04 | Block 2 |
| FR-05 | Block 1, y Block 2 comprueba los textos dentro de la imagen |
| FR-06 | Block 3 |
| NFR-01 | Block 1 y Block 2. Strategy: usuario 10001, solo lectura, `cap_drop: ALL`, `no-new-privileges` y una sonda dentro del contenedor |
| NFR-02 | Block 1 y Block 2. Strategy: `.dockerignore` con lista permitida, bases por SHA-256 y comparación de la imagen con su base |
| NFR-03 | Block 3. Strategy: `git diff` vacío en `app/` y `frontend/src/`; `scripts/pruebas.py` controla el 80 % |

Ningún test de Pytest usa Docker ni la red. El comportamiento real lo comprueba `scripts/probar_contenedor.py`, en GitHub y, si
Docker está disponible, en el equipo local. Lo que solo existe con el Pull Request abierto se informa en VERIFY como pendiente de observar
y se registra en CLOSEOUT en un comentario del Pull Request. La publicación no se ejecuta en este ticket.

El impacto y la arquitectura los revisaron dos agentes que no escribieron la spec. Sus 10 y 16 hallazgos están incorporados.
`CHANGELOG.md` se actualiza en CLOSEOUT, con una sección propia para 0.2.0.

## Dependencies between blocks
Block 2 prueba la imagen de Block 1. Block 3 documenta los comandos de Block 1 y los nombres de Block 2. Orden: 1, 2, 3.

## Block 1 — Imagen, Compose y licencias

**Files**
- `Dockerfile` (new) — la imagen
- `.dockerignore` (new) — lo único que entra en la construcción
- `compose.yaml` (new) — el comando de inicio y sus restricciones
- `LICENSE` (new) — licencia MIT
- `THIRD_PARTY_NOTICES.md` (modified) — alcance de MIT y componentes de la imagen
- `tests/test_imagen.py` (new) — tests de la imagen y de Compose
- `tests/test_licencias.py` (modified) — tests de las licencias

**Logic**
Implements FR-01, FR-02, FR-05, NFR-01 y NFR-02.

| Etapa | Base | Qué hace |
|---|---|---|
| `pantalla` | `node:22.23.4-trixie-slim` | `npm ci --ignore-scripts`, `npm run build` y reunión de los textos de licencia en una carpeta |
| `uv` | `ghcr.io/astral-sh/uv:0.13.6` | Aporta el programa `uv` |
| `base` | `python:3.12.16-slim-trixie` | Única referencia a Python, para las dos etapas siguientes |
| `servidor` | `base` | `uv sync --locked --no-dev` en `/app/.venv`, con los `.pyc` ya compilados y `UV_PYTHON_DOWNLOADS=never`. Reúne todo `/app` y normaliza los permisos de lectura, que dependen del equipo que clona |
| final | `base` | Copia solo `/app` desde `servidor`: `app/`, `.venv`, `frontend/dist`, `LICENSE`, `THIRD_PARTY_NOTICES.md` y `licenses/` |

- Las tres bases externas llevan su versión y el SHA-256 de su índice. Node y `uv` tienen las mismas versiones que `ci.yml`. La etapa final no usa `RUN` ni modifica nada fuera de `/app`.
- `USER 10001:10001`. Inicia `uvicorn app.main:app` en `0.0.0.0:8000` dentro del contenedor.
- Healthcheck: un comando de Python, con `http.client` para ignorar un proxy, pide `/api/operaciones` y exige estado 200. Cada 10 segundos, con 3 de límite y 3 intentos.
- `.dockerignore`: excluye todo y admite por nombre los archivos de las etapas. Al final, donde decide la última regla, quedan afuera los tests de la pantalla, los `.env` y `__pycache__`.
- `compose.yaml`: un servicio, con la imagen `paytrace:local`, `127.0.0.1:8000:8000`, `read_only`, `cap_drop: [ALL]`, `no-new-privileges:true` e `ipc: none`, que quita las carpetas de memoria compartida.
- `LICENSE`: texto MIT original, "Copyright (c) 2026 Carina Correjidor".
- `THIRD_PARTY_NOTICES.md`: qué cubre MIT y qué no; las 14 dependencias de Python; lo que queda en la pantalla compilada (React, React DOM, Scheduler, y fragmentos de Vite y Rolldown); la imagen base, con Python, `pip` y los programas de Debian. Indica dónde está cada texto dentro de la imagen.
- En la imagen, `licenses/` contiene los textos de IBM Plex, desde `frontend/src/fuentes/`, y de los cinco componentes de la pantalla, desde `node_modules`. El repositorio no incluye esos cinco componentes, así que no versiona sus textos. Los de Python están en `.venv`, y los de Debian, en `/usr/share/doc`. DAW no está en la imagen.

**Error handling**
- Base sin versión inmutable — el test la rechaza.
- Archivo agregado a la lista permitida o a la etapa final — el test falla y muestra la diferencia.
- Usuario administrador, puerto en todas las interfaces o restricción quitada — el test la rechaza.
- Aplicación sin respuesta o con error 500 — el comando del healthcheck termina con un código distinto de 0.
- Licencia faltante o alterada, o componente sin atribución — el test lo rechaza.
- Node o `uv` con una versión distinta de la de `ci.yml` — el test lo rechaza, para que una propuesta de Dependabot no separe la imagen del CI.

**Required tests**
- [ ] `tests/test_imagen.py::test_base_sin_version_inmutable_rechazada` — error con una base sin SHA-256; valida AC-12
- [ ] `tests/test_imagen.py::test_archivo_no_permitido_rechazado` — error si `.dockerignore` o la etapa final admiten otro archivo; valida AC-12
- [ ] `tests/test_imagen.py::test_restriccion_faltante_rechazada` — error sin usuario propio, sin una restricción o con otro puerto; valida AC-02 y AC-11
- [ ] `tests/test_imagen.py::test_estado_sano_con_la_aplicacion` — el comando del healthcheck, con solo el puerto cambiado por uno libre, termina en 0 contra la aplicación real; valida AC-03
- [ ] `tests/test_imagen.py::test_estado_con_error_sin_respuesta` — el mismo comando falla con el puerto cerrado y con un error 500; valida AC-04
- [ ] `tests/test_licencias.py::test_licencia_propia_faltante_o_alterada` — error si cambia el texto MIT o su titular; valida AC-09
- [ ] `tests/test_licencias.py::test_componente_de_la_imagen_faltante_en_atribuciones` — error si una dependencia de ejecución de `uv.lock` o de la pantalla no figura; valida AC-09
- [ ] `tests/test_imagen.py::test_version_distinta_de_ci_rechazada` — error si Node o `uv` difieren entre `Dockerfile` y `ci.yml`; valida AC-12

**Completion criterion**
Los ocho tests pasan y `git diff` no muestra cambios en `app/` ni en `frontend/src/`.

## Block 2 — Prueba, check y publicación

**Files**
- `scripts/probar_contenedor.py` (new) — construye, inicia y comprueba el contenedor
- `.github/workflows/ci.yml` (modified) — job `contenedor`
- `.github/workflows/publicar.yml` (new) — publicación manual
- `.github/dependabot.yml` (modified) — imágenes base
- `README.md` (modified) — el noveno control
- `tests/test_probar_contenedor.py` (new) — tests del script
- `tests/test_publicar.py` (new) — tests de la publicación
- `tests/test_ci.py` (modified) — el job nuevo
- `tests/test_seguridad.py` (modified) — el ecosistema nuevo
- `tests/test_documentacion.py` (modified) — nueve controles en el README

**Logic**
Implements FR-03, FR-04, NFR-01 y NFR-02.
- `scripts/probar_contenedor.py` usa solo la biblioteca estándar. Recibe el ejecutor de comandos como parámetro, igual que `scripts/pruebas.py`, y separa las funciones puras que evalúan los datos:

| Comprobación | Cómo |
|---|---|
| Estado | `docker compose up --wait --wait-timeout 60`, después de construir |
| Aplicación | La página y sus archivos, cinco operaciones y el diagnóstico completo de OP-0001 |
| Puerto | Docker informa solo `127.0.0.1:8000` |
| Privilegios | Una sonda dentro del contenedor lee el usuario y las capacidades de cada proceso |
| Escritura | La sonda recorre las carpetas y prueba la escritura. Omite solo `/proc` y `/sys`, que son interfaces del núcleo |
| Contenido | Exporta la imagen y su base, y compara tipo, permisos, dueño y contenido. Fuera de `/app` no puede haber nada agregado, cambiado ni borrado; dentro, solo la lista permitida, sin escritura para el usuario. En `.venv` admite únicamente la estructura que crea `uv`, porque las dependencias traen archivos con nombre de test |
| Licencias | Cada paquete de `.venv` tiene su texto y figura en `THIRD_PARTY_NOTICES.md`; están los de la pantalla y el de Python |

- Informa todos los problemas juntos y termina con 1. Si algo falla, muestra antes el registro de la aplicación. Siempre borra los contenedores y la red que creó, con un nombre de proyecto propio. Conserva la imagen `paytrace:local`, que es la que se publica.
- `ci.yml`: el job `contenedor`, de nombre "Contenedor", descarga el código y corre `python3 scripts/probar_contenedor.py`. Tiene `timeout-minutes: 10` y los cinco jobs actuales no cambian.
- `publicar.yml`: solo `workflow_dispatch`, sin parámetros; se elige el tag al iniciarlo. `contents: read` para todo y `packages: write` en su único job. `timeout-minutes: 15` y un grupo de concurrencia fijo, sin cancelar la corrida en curso. Pasos:
  1. Comprobar que la referencia es un tag `vX.Y.Z` igual a la versión de `pyproject.toml`.
  2. Correr `scripts/probar_contenedor.py`.
  3. Iniciar sesión en GHCR con el token temporal, por la entrada estándar.
  4. Consultar GHCR por código HTTP. El paquete debe existir (200) y la versión no (404). Cualquier otra respuesta es un error.
  5. Publicar `paytrace:local`, la imagen ya probada, con una sola etiqueta, `X.Y.Z`, sin `latest`.
- El workflow no crea el paquete, porque GitHub documenta de dos maneras su visibilidad inicial. Después del merge y con autorización, el paquete se crea a mano, se comprueba que es privado y recién entonces se le da acceso al repositorio.
- `dependabot.yml`: ecosistema `docker` en `/`, con los mismos límites. Ignora las versiones menores y mayores de `python`, porque el proyecto admite solo 3.12, y las mayores de `node`.

**Input validation**
- Tag elegido al publicar: `v` y tres números separados por puntos, igual a la versión del proyecto. Llega por variables de entorno, sin insertarse en el comando.

**Error handling**
- Aplicación sin respuesta o con otro resultado — el script lo informa y termina con 1.
- Proceso administrador, capacidad, carpeta con escritura o puerto abierto de más — el script lo informa y termina con 1.
- Archivo de más o licencia faltante — el script muestra la ruta y termina con 1.
- Docker ausente o un comando con error — el script lo informa, limpia y termina con 1.
- Referencia que no es un tag válido, u otra versión — la publicación termina antes de construir.
- Versión ya publicada — la publicación termina sin reemplazarla.
- Paquete inexistente o consulta fallida — la publicación termina con error, sin suponer que la versión está libre.
- Permiso, disparador, acción o job alterado — los tests comparan los archivos completos y lo rechazan.

**Required tests**
- [ ] `tests/test_probar_contenedor.py::test_contenedor_correcto_aprobado` — termina en 0, limpia y conserva la imagen; valida AC-01 y AC-05
- [ ] `tests/test_probar_contenedor.py::test_respuesta_invalida_rechazada` — error con otra página, lista o diagnóstico; valida AC-06
- [ ] `tests/test_probar_contenedor.py::test_privilegio_no_autorizado_rechazado` — error con un proceso administrador, una capacidad, una carpeta con escritura u otro puerto; valida AC-02, AC-06 y AC-11
- [ ] `tests/test_probar_contenedor.py::test_archivo_de_mas_rechazado` — error con un `.env`, un test, un registro de DAW, o un archivo del sistema agregado, cambiado o borrado; valida AC-06 y AC-12
- [ ] `tests/test_probar_contenedor.py::test_licencia_faltante_en_la_imagen` — error si falta un texto o hay un paquete sin atribución; valida AC-09
- [ ] `tests/test_probar_contenedor.py::test_docker_con_error_limpia_y_falla` — error si Docker no está o un comando falla, con el registro de la aplicación; valida AC-06
- [ ] `tests/test_ci.py::test_checks_con_nombre_fijo` — error si cambia el job "Contenedor" o uno de los cinco actuales; valida AC-05 y AC-13
- [ ] `tests/test_publicar.py::test_etiqueta_valida_aceptada` — el paso real acepta un tag igual a la versión; valida AC-07
- [ ] `tests/test_publicar.py::test_etiqueta_invalida_rechazada` — el paso real termina con error con una rama, otro formato u otra versión; valida AC-08
- [ ] `tests/test_publicar.py::test_version_ya_publicada_rechazada` — el paso real termina con error si la versión existe; valida AC-08
- [ ] `tests/test_publicar.py::test_consulta_fallida_rechazada` — el paso real termina con error si el paquete no existe o GHCR responde 403 o 500; valida AC-08
- [ ] `tests/test_publicar.py::test_publicacion_alterada_rechazada` — error con otro disparador, permiso, secreto o sin la prueba previa; valida AC-07
- [ ] `tests/test_seguridad.py::test_ecosistema_de_dependabot_faltante` — error si falta `docker` o sus límites de versiones; valida AC-12
- [ ] `tests/test_documentacion.py::test_check_obligatorio_faltante_en_el_readme` — error si falta uno de los nueve controles; valida AC-10

**Completion criterion**
Los catorce tests pasan. Con Docker disponible, `python3 scripts/probar_contenedor.py` termina en 0; si no lo está, el check "Contenedor"
en verde en el Pull Request es condición para hacerlo obligatorio.

## Block 3 — Documentación y versión

**Files**
- `README.md` (modified) — Docker y licencia
- `docs/hitos-del-curso.md` (modified) — M7 completo y estado de los tags
- `docs/aprendizajes-m7.md` (modified) — textos que dan el M7 por incompleto
- `docs/mejoras-futuras.md` (modified) — riesgo de ocultamiento en DAW
- `AGENTS.md` (modified) — despliegue y control nuevo
- `pyproject.toml` (modified) — versión 0.2.0
- `uv.lock` (modified) — versión 0.2.0
- `frontend/package.json` (modified) — versión 0.2.0
- `frontend/package-lock.json` (modified) — versión 0.2.0
- `tests/test_documentacion.py` (modified) — tests de este bloque

**Logic**
Implements FR-06 y NFR-03.
- `README.md`: requisitos, inicio, estado, detención y problemas frecuentes con Docker. El inicio actual se conserva. Indica la licencia y que la imagen es para `linux/amd64`. La estructura nombra la prueba del contenedor y la publicación.
- `docs/hitos-del-curso.md`: M7 completo en `8f751a3`, único commit de su celda, con el cierre original `a24cddc` en Evidencia; los Pull Requests #9 y #10; `curso-m7`, publicado con su release; `v0.2.0`, todavía reservado.
- `docs/aprendizajes-m7.md`: se corrige el estado de los controles de seguridad con lo observado en el PR #10, también en el resumen. La evidencia histórica de L5 y L7 y las citas de Carina no cambian.
- `docs/mejoras-futuras.md`: el riesgo medio de ocultamiento de credenciales en DAW, con su origen y sin corregirlo.
- La versión se cambia a mano en los cuatro archivos; `package-lock.json` la tiene dos veces. Ninguna dependencia se actualiza.

**Error handling**
- Paso de Docker faltante en el README — el test lo nombra.
- Tag publicado sin su release, o M7 incompleto — el test lo rechaza.
- Riesgo pendiente faltante — el test lo nombra.
- Versión distinta en uno de los cuatro archivos — el test lo rechaza.

**Required tests**
- [ ] `tests/test_documentacion.py::test_paso_de_docker_faltante_en_el_readme` — error si falta instalar, iniciar o detener; valida AC-10
- [ ] `tests/test_documentacion.py::test_tag_publicado_sin_release_rechazado` — error si `curso-m7-base` o `curso-m7` no figuran publicados con su release; valida AC-10
- [ ] `tests/test_documentacion.py::test_m7_incompleto_rechazado` — error si M7 no figura confirmado en `8f751a3`; valida AC-10
- [ ] `tests/test_documentacion.py::test_riesgo_pendiente_faltante_rechazado` — error si falta el riesgo de DAW en las mejoras; valida AC-10
- [ ] `tests/test_documentacion.py::test_version_distinta_rechazada` — error si un archivo del proyecto tiene otra versión; valida AC-07 y AC-13

**Completion criterion**
Los cinco tests pasan, las citas de Carina son idénticas a las de `main` y los lockfiles cambian solo en la versión de PayTrace.

## Final verification
- `uv run --locked python scripts/pruebas.py` termina en 0 con 80 % o más en líneas, ramas y funciones, y pasan estilo, tipos y compilación (AC-13).
- `git diff main` no muestra cambios en `app/` ni en `frontend/src/`.
- Los nueve checks quedan en verde en el Pull Request. Recién entonces "Contenedor" se suma a la regla de `main`.
