# Spec FEAT-003: Integración continua en GitHub Actions

**OpenSpec change:** openspec/changes/feat-003-ci-github-actions

| Field | Value |
|-------|-------|
| Ticket | FEAT-003 |
| Tier | FEATURE |
| Date | 2026-12-30 |
| Spec loops | 2 |
| Loops since last human decision | 2 |

## Summary
Un workflow de GitHub Actions con cinco jobs independientes, uno por check. Los comandos de cada job
son los mismos que se usan en el equipo local: Ruff, Oxlint, `tsc`, Vite, Vitest y un script nuevo,
`scripts/pruebas.py`, que corre las dos suites y une su cobertura. Son tres bloques: linters, script
y workflow. La elección de linters está en `docs/adr/adr-002-linters-ruff-y-oxlint.md`.

## Coverage: change → blocks
| Requirement | Covered by |
|---|---|
| FR-01 | Block 3 |
| FR-02 | Block 1, Block 2, Block 3 |
| FR-03 | Block 2 |
| NFR-01 | Block 3. Strategy: `uv sync --locked` y `npm ci`, que fallan si el lockfile no coincide |
| NFR-02 | Block 3. Strategy: `timeout-minutes: 10` en cada job |
| NFR-03 | Block 3. Strategy: `permissions: contents: read`, acciones fijadas por SHA y ningún secreto |

AC-01 y AC-02 se comprueban además con corridas reales en el Pull Request: una verde, una roja con un
test del servidor y otro de la pantalla modificados a propósito, y otra verde después de restaurarlos.

**Corrección desde CODE, 2026-12-30.** coverage.py 7 escribe `FN:inicio,fin,nombre` y DAW espera
`FN:inicio,nombre`, así que cuenta cada función dos veces y mide 50 % donde hay 100 %. Block 2 suma la
conversión del reporte, sin cambiar sus datos y sin modificar DAW. Block 1 y Block 3 quedan igual.

**Configuración de DAW.** Durante este ticket, `.daw/config.yml` sigue con `uv run --locked pytest`, porque
queda registrada al salir de CLASSIFY. El cambio a `scripts/pruebas.py`, con los tests de la pantalla en
`tests.local.paths`, se hace en IDLE después del merge. Recién ahí DAW ejecuta las dos suites.

## Dependencies between blocks
Block 3 usa los comandos de Block 1 y Block 2. Block 1 y Block 2 comparten `pyproject.toml`. Orden: 1, 2, 3.

## Block 1 — Linters y verificación de tipos

**Files**
- `pyproject.toml` (modified) — `ruff` en el grupo `dev` y su configuración
- `uv.lock` (modified) — lo actualiza `uv lock`
- `frontend/package.json` (modified) — `oxlint` 1.100.0 en `devDependencies` y scripts `lint` y `typecheck`
- `frontend/package-lock.json` (modified) — lo actualiza `npm install --ignore-scripts`
- `frontend/.oxlintrc.json` (new) — reglas de la pantalla
- `frontend/src/App.test.tsx` (modified) — aserción explícita en tres tests
- `.gitignore` (modified) — ignora `/coverage/`, donde DAW ya escribe su reporte
- `tests/test_calidad.py` (new) — tests de este bloque

**Logic**
Implements FR-02 (estilo y tipos).
- Ruff: `line-length = 100`, `target-version = "py312"`, reglas `E`, `F`, `W`, `I`, `B`, `UP`, `SIM` y
  `C4`. `extend-exclude` suma `.daw` y `.claude`, que son del framework y no se modifican. No se controla
  el formato.
- Oxlint: categoría `correctness` como error, con los plugins `eslint`, `typescript`, `unicorn`, `oxc`,
  `react`, `jsx-a11y`, `import` y `vitest`; `react/rules-of-hooks` y `react/exhaustive-deps` como error;
  `jsx-a11y/no-redundant-roles` y `jsx-a11y/prefer-tag-over-role` apagadas, por lo que explica el ADR-002.
- Scripts de npm: `lint` es `oxlint --deny-warnings` y `typecheck` es `tsc`, que ya tiene `noEmit`.
- `vitest/expect-expect` señala `test_cambiar_de_operacion_borra_el_diagnostico`, `test_aviso_operacion_ok`
  y `test_aviso_caso_no_cubierto`: sus comprobaciones están en funciones auxiliares. Cada uno suma un
  `expect` propio y significativo sobre lo que muestra la pantalla. No se cambia ningún otro test.
- `scripts` de instalación desactivados: `ruff` y `oxlint` funcionan sin ellos.

**Error handling**
- Código Python con un import sin usar — Ruff termina con código 1 y nombra la regla `F401`.
- Script `lint` o `typecheck` faltante en `frontend/package.json` — el test falla y nombra el script.

**Required tests**
- [ ] `test_estilo_invalido_rechazado` — Ruff, con la configuración del proyecto, rechaza un import sin usar; valida AC-03
- [ ] `test_framework_excluido_del_estilo` — en una carpeta temporal con la configuración del proyecto, `ruff check .`
      ignora un archivo inválido de `.daw/` y rechaza el mismo archivo fuera de ella
- [ ] `test_comando_de_pantalla_faltante` — `lint` y `typecheck` existen y `lint` no admite advertencias; valida AC-03

**Completion criterion**
Los tres tests pasan, y `uv run ruff check .`, `npm --prefix frontend run lint` y
`npm --prefix frontend run typecheck` terminan con código 0.

## Block 2 — Un comando para las dos suites

**Files**
- `scripts/pruebas.py` (new) — corre las suites, une la cobertura y controla el mínimo
- `pyproject.toml` (modified) — suma `--cov=scripts` a las opciones de Pytest
- `frontend/vite.config.ts` (modified) — suma el reporte `lcovonly`
- `tests/conftest.py` (new) — entrega el LCOV de Python en el formato de funciones que lee DAW
- `tests/test_pruebas.py` (new) — tests de este bloque

**Logic**
Implements FR-03 y FR-02 (cobertura del servidor). Solo usa la biblioteca estándar.
- Uso: `uv run --locked python scripts/pruebas.py [--parte servidor|pantalla|todas] [test ...]`.
- Sin tests elegidos corre la parte indicada, `todas` por defecto. Las dos suites corren a la vez, y la
  salida de cada una se muestra completa y por separado. El código final es 0 solo si ambas terminan en 0.
- El servidor corre con el mismo intérprete, `sys.executable -m pytest`, y escribe `coverage/servidor.info`.
  La pantalla corre con `frontend/node_modules/.bin/vitest run --coverage` desde `frontend/`.
- La raíz del proyecto es un parámetro de `main`, para que los tests usen una carpeta temporal y no toquen
  la cobertura real.
- Con `todas`, escribe `coverage/lcov.info`: el reporte del servidor seguido del de la pantalla, con el
  prefijo `frontend/` en cada línea `SF:`. Ese archivo se borra al empezar, para no dejar uno viejo.
- Mínimo del 80 % para líneas, ramas y funciones del servidor, calculado desde su LCOV; por debajo,
  termina con código 1. La pantalla ya tiene sus umbrales en `vite.config.ts`.
- Con tests elegidos no mide cobertura en la pantalla (sin `--coverage`), no controla mínimos y no escribe
  ni borra el reporte conjunto. Un identificador
  `frontend/src/X.test.tsx::nombre` va a Vitest, con el nombre escapado como expresión regular y anclado
  al final; cualquier otro va a Pytest sin cambios.
- Vitest termina en 0 aunque ningún test coincida con el nombre. Por eso, con tests elegidos, se pide su
  reporte JSON en una carpeta temporal y es un error que se ejecuten menos tests que los pedidos.
- Los comandos se ejecutan como lista de argumentos, sin shell.
- `tests/conftest.py`: `normalizar_lcov(texto) -> str` convierte cada `FN:inicio,fin,nombre` en
  `FN:inicio,nombre` y deja igual el resto, incluido un `FN` que ya tiene dos campos. Al terminar Pytest,
  se aplica al archivo LCOV pedido con `--cov-report`, si existe. Vale para la corrida de DAW y para la
  del script. Se puede quitar cuando DAW lea el formato nuevo.
- `ejecutar` es la única función que inicia procesos, y es un parámetro de `main`. Un test la ejecuta con
  procesos reales y triviales. El punto de entrada (`if __name__ == "__main__"`) se cubre con
  `runpy` o un proceso medido, sin excluir líneas de la cobertura.

**Input validation**
- `--parte`: solo `servidor`, `pantalla` o `todas`; otro valor termina con código 2.
- `test`: texto sin `-` inicial, porque la herramienta lo leería como opción; si no, código 2.

**Error handling**
- Una suite falla — código 1, después de mostrar la salida de las dos.
- Cobertura del servidor insuficiente en una de las tres medidas — código 1, con la medida y su valor.
- Dependencias de la pantalla faltantes (`vitest` no existe) — código 127 y el comando para instalarlas.
- Reporte de cobertura faltante después de una suite aprobada — código 1 y el nombre del archivo.
- Identificador de test inválido, con `-` inicial — código 2, sin ejecutar nada.
- Test elegido inexistente en la pantalla — código 1 y el aviso de que no se ejecutó.

**Required tests**
- [ ] `test_reporte_conjunto_con_ambas_partes` — el LCOV final tiene `app/` y `frontend/src/`; valida AC-04
- [ ] `test_reparto_de_tests_elegidos` — cada identificador llega a su herramienta, con el nombre escapado
- [ ] `test_suite_fallida_termina_con_error` — error si falla cualquiera de las dos, y la salida nombra el test fallido; valida AC-02 y AC-04
- [ ] `test_cobertura_insuficiente_rechazada` — error por líneas, ramas y funciones, cada una por separado; valida AC-03
- [ ] `test_dependencias_de_pantalla_faltantes` — error 127 por `vitest` faltante, con el comando de instalación
- [ ] `test_reporte_faltante_es_error` — error por reporte faltante: no se informa cobertura que no se midió
- [ ] `test_identificador_invalido_rechazado` — identificador inválido: no se inicia ningún proceso
- [ ] `test_elegido_inexistente_es_error` — error si Vitest no ejecuta el test pedido (faltante)
- [ ] `test_lcov_con_funciones_compatibles` — convierte las líneas `FN` de tres campos y no altera ningún otro dato
- [ ] `test_ejecutar_procesos_reales` — corre dos procesos triviales y devuelve sus códigos en orden

**Completion criterion**
Los diez tests pasan, `daw test green 2` mide el 100 % de las funciones y `uv run --locked python scripts/pruebas.py` corre las 194 pruebas previas más las
nuevas, termina en 0 deja `scripts/pruebas.py` con el 100 % de sus líneas
cubiertas y `coverage/lcov.info` con archivos de `app/`, `scripts/` y `frontend/src/`.

## Block 3 — Workflow y documentación

**Files**
- `.github/workflows/ci.yml` (new) — los cinco checks
- `.daw/config.yml` (new) — configuración de DAW del proyecto, escrita en IDLE antes de abrir el ticket
- `AGENTS.md` (modified) — Ruff ya incorporado, Oxlint, comandos de estilo, tipos y tests en
  Stack y Testing, y las carpetas `scripts/` y `.github/` en Architecture conventions
- `README.md` (modified) — controles de cada Pull Request, comando único de tests y carpetas nuevas en Estructura
- `tests/test_ci.py` (new) — tests de este bloque

**Logic**
Implements FR-01, FR-02, NFR-01, NFR-02 y NFR-03.
- Disparadores: `pull_request` y `push` a `main`. No se usa `pull_request_target`.
- `permissions: contents: read` para todo el workflow. `actions/checkout` con `persist-credentials: false`.
- `concurrency`: en un Pull Request, el grupo es su número y una corrida nueva cancela la anterior. En
  `main`, el grupo es el SHA del commit, para que ninguna actualización quede sin controlar.
- Todos los jobs: `ubuntu-24.04`, `timeout-minutes: 10`, sin `continue-on-error`.

| Job | Nombre del check | Comandos |
|---|---|---|
| `tests-servidor` | Tests y cobertura del servidor | `uv sync --locked`, `uv run --locked python scripts/pruebas.py --parte servidor` |
| `tests-pantalla` | Tests y cobertura de la pantalla | `npm ci --ignore-scripts`, `npm test` |
| `estilo` | Estilo | `uv sync --locked`, `uv run --locked ruff check .`, `npm ci --ignore-scripts`, `npm run lint` |
| `tipos` | Tipos | `npm ci --ignore-scripts`, `npm run typecheck` |
| `compilacion` | Compilación | `npm ci --ignore-scripts`, `npm run build` |

- Acciones fijadas por SHA, con la versión en un comentario: `actions/checkout` v7.0.1
  (`3d3c42e5aac5ba805825da76410c181273ba90b1`), `actions/setup-node` v7.2.0
  (`8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`) y `astral-sh/setup-uv` v10.4.2
  (`36300bab3f61b84e19f32b6bd26b7897f3c7e951`).
- Node 22.23.4 y uv 0.13.6, exactos. De Python se fija la versión menor, 3.12, por `requires-python`.
- `setup-uv` con `enable-cache: false` y `setup-node` sin caché: ninguna corrida reutiliza archivos de otra.
- `tests/test_ci.py` analiza el workflow como texto, sin sumar un lector de YAML. Una función devuelve los
  problemas encontrados, y cada regla se prueba con el archivo real y con una copia alterada. Exige una
  única aparición de `permissions:`, así un permiso agregado en un job también se detecta.
- Los comandos de npm corren con `working-directory: frontend`.

**Error handling**
- Acción sin SHA de 40 caracteres — error que nombra la línea.
- Permiso de escritura no autorizado, o uso de `secrets`, en el workflow o en un job — error que lo nombra.
- Límite de tiempo faltante o mayor a 10 minutos — error que nombra el job.
- Lockfile inválido respecto de las dependencias declaradas — `uv sync --locked` o `npm ci` terminan con
  error antes de los tests.

**Required tests**
- [ ] `test_checks_con_nombre_fijo` — los cinco nombres de la tabla y los dos disparadores; valida AC-01
- [ ] `test_accion_sin_version_fija_rechazada` — error si una acción usa una etiqueta; valida AC-07
- [ ] `test_permiso_o_secreto_no_autorizado` — error con otro permiso, también dentro de un job, o con un secreto; valida AC-07
- [ ] `test_limite_de_tiempo_faltante` — error si un job no tiene límite o pasa de 10 minutos; valida AC-06
- [ ] `test_instalacion_sin_lockfile_rechazada` — error si una instalación no usa `--locked` o `npm ci`; valida AC-05
- [ ] `test_lockfile_invalido_rechazado` — en un proyecto temporal sin dependencias y sin red, `uv sync --locked`
      acepta el lockfile correcto y termina con error, por su mensaje, si cambian los requisitos; valida AC-05

**Completion criterion**
Los seis tests pasan. En el Pull Request, los cinco checks terminan en verde; con un test de cada parte
modificado a propósito, los dos checks de tests terminan en rojo y nombran el test.

## Final verification
- `uv run --locked python scripts/pruebas.py`, los dos linters, los tipos y la compilación terminan en 0.
- El comportamiento de la aplicación no cambia: no se modifica ningún archivo de `app/` ni, en
  `frontend/src/`, otro archivo que `App.test.tsx`.
- Los nombres de los checks observados en GitHub quedan registrados para la protección de `main`.
