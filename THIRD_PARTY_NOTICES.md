# Atribuciones de terceros

La licencia MIT del archivo `LICENSE` cubre el código propio de PayTrace.

No cubre los materiales de terceros que se detallan abajo. Cada uno conserva su titular y su licencia:

- **En el repositorio:** DAW e IBM Plex.
- **En la imagen de Docker:** IBM Plex, las dependencias de Python, los componentes de la pantalla y
  la imagen base. Node y `uv` solo se usan para construirla y no quedan adentro.

## DAW

DAW — Dilux Agentic Workflow es el flujo de trabajo con el que se desarrolló el proyecto. No forma
parte de la aplicación ni está en la imagen de Docker.

| Dato | Valor |
|---|---|
| Titular | Copyright 2026 Pablo Ariel Di Loreto |
| Versión | 0.57.1, commit fdf8fcb931d1de0ad8b61b816af225f90489856a |
| Origen | <https://github.com/DiluxOne/dilux-agentic-workflow> |
| Licencia | Apache License 2.0 |
| Ubicación | `.daw/`, `.claude/`, `.daw-installed.json`, `CLAUDE.md`, y los bloques de DAW en `AGENTS.md` y `.gitignore` |
| Texto de licencia | `licenses/daw/LICENSE` y `licenses/daw/NOTICE` |

El instalador de DAW adaptó el encabezado de estos cinco archivos de `.claude/agents/` al formato de
Claude Code. El resto de su contenido es igual al original:

- `daw-arch-auditor.md`
- `daw-impact-scanner.md`
- `daw-implementer.md`
- `daw-module-verifier.md`
- `daw-sec-auditor.md`

## IBM Plex

IBM Plex Sans e IBM Plex Mono son las tipografías de la pantalla. Se incluyen sin modificar.

| Dato | Valor |
|---|---|
| Titular | Copyright © 2017 IBM Corp. with Reserved Font Name "Plex" |
| Versión | Paquetes `@fontsource/ibm-plex-sans` y `@fontsource/ibm-plex-mono` 6.0.1 |
| Origen | <https://github.com/IBM/plex>, distribuido por <https://fontsource.org> |
| Licencia | SIL Open Font License 1.1 |
| Ubicación | `frontend/src/fuentes/` |
| Texto de licencia | `frontend/src/fuentes/LICENSE-ibm-plex-sans.txt` y `frontend/src/fuentes/LICENSE-ibm-plex-mono.txt` |
| En la imagen | Tipografías en `/app/frontend/dist/assets/` y licencias en `/app/licenses/ibm-plex/` |

## Dependencias de Python

La aplicación las usa para funcionar. Las versiones están en `uv.lock`. En la imagen, el texto de cada
licencia está en `/app/.venv/lib/python3.12/site-packages/`, dentro de la carpeta
`<paquete>-<versión>.dist-info/licenses/`.

| Componente | Titular | Licencia |
|---|---|---|
| `annotated-doc` | Copyright (c) 2025 Sebastián Ramírez | MIT |
| `annotated-types` | Copyright (c) 2022 the contributors | MIT |
| `anyio` | Copyright (c) 2018 Alex Grönholm | MIT |
| `click` | Copyright 2014 Pallets | BSD-3-Clause |
| `fastapi` | Copyright (c) 2018 Sebastián Ramírez | MIT |
| `h11` | Copyright (c) 2016 Nathaniel J. Smith and other contributors | MIT |
| `idna` | Copyright (c) 2013-2026, Kim Davies and contributors | BSD-3-Clause |
| `opentelemetry-api` | Copyright The OpenTelemetry Authors | Apache-2.0 |
| `pydantic` | Copyright (c) 2017 to present Pydantic Services Inc. and individual contributors | MIT |
| `pydantic-core` | Copyright (c) 2022 Samuel Colvin | MIT |
| `starlette` | Copyright © 2018, Encode OSS Ltd | BSD-3-Clause |
| `typing-extensions` | Python Software Foundation | PSF-2.0 |
| `typing-inspection` | Copyright (c) Pydantic Services Inc. 2025 to present | MIT |
| `uvicorn` | Copyright © 2017-present, Encode OSS Ltd | BSD-3-Clause |

`uv` deja además en `/app/.venv/bin/` los scripts de activación de virtualenv, Copyright (c) 2020-202x The
virtualenv developers, MIT. Cada archivo lleva su licencia adentro.

`pydantic-core` está compilado e incluye componentes de Rust. El paquete original los enumera con su
licencia en `pydantic_core-<versión>.dist-info/sboms/`, pero no trae el texto de cada una.

## Componentes de la pantalla

Su código queda dentro de la pantalla compilada: React, React DOM y Scheduler, y fragmentos que agregan
Vite y Rolldown al compilar. Las versiones están en `frontend/package-lock.json`. El repositorio no
incluye estos componentes, así que sus licencias están solo en la imagen.

| Componente | Titular | Licencia | Texto en la imagen |
|---|---|---|---|
| `react` | Copyright (c) Meta Platforms, Inc. and affiliates | MIT | `/app/licenses/react/` |
| `react-dom` | Copyright (c) Meta Platforms, Inc. and affiliates | MIT | `/app/licenses/react-dom/` |
| `scheduler` | Copyright (c) Meta Platforms, Inc. and affiliates | MIT | `/app/licenses/scheduler/` |
| `vite` | Copyright (c) 2019-present, VoidZero Inc. and Vite contributors | MIT | `/app/licenses/vite/` |
| `rolldown` | Copyright (c) 2024-present VoidZero Inc. & Contributors | MIT | `/app/licenses/rolldown/` |

Los textos de Vite y Rolldown incluyen también las licencias del código de terceros que usan.

## Imagen base

La imagen parte de la imagen oficial `python` sobre Debian, sin modificarla.

| Componente | Licencia | Texto en la imagen |
|---|---|---|
| Python | PSF-2.0 | `/usr/local/lib/python3.12/LICENSE.txt` |
| `pip` | MIT | `/usr/local/lib/python3.12/site-packages/`, en la carpeta `pip-<versión>.dist-info/` |
| Programas de Debian | La de cada paquete; algunos usan la GPL | `/usr/share/doc/<paquete>/copyright` y `/usr/share/common-licenses/` |

El código fuente de los programas de Debian está en <https://sources.debian.org> y, para versiones
anteriores, en <https://snapshot.debian.org>.
