# AGENTS.md — PayTrace

## Language

Working language: Español.

## What this project is

PayTrace ayuda a analistas de pagos a diagnosticar
transferencias fallidas o pendientes mediante reglas
deterministas y evidencia del trace.

Todos los datos son simulados.

**Reference PRD:** `PRD.md`

---

## Stack

| Field | Value |
|---|---|
| Language | Python 3.12 |
| Runtime | Python 3.12 |
| Framework | FastAPI + Uvicorn |
| Database | N/A - memoria y archivos JSON |
| Test runner | Pytest + HTTPX |
| Linter / formatter | Ruff como linter; el formato no se controla |
| Package manager | uv |
| Frontend | React + TypeScript + Vite, compilado y servido por FastAPI |
| Frontend runtime | Node 22 (desde 22.22.2), 24 (desde 24.15) o 26 en adelante, solo para compilar y probar |
| Frontend test runner | Vitest + Testing Library |
| Frontend linter | Oxlint |
| Frontend package manager | npm |
| Deployment | Docker Compose, con `docker compose up --build`. Publicación manual en GHCR, todavía sin usar (`.github/workflows/publicar.yml`) |

## Testing

| Field | Value |
|---|---|
| Coverage floor — line | 80% |
| Coverage floor — branch | 80% |
| Coverage floor — function | 80% |
| How both suites are run | `uv run --locked python scripts/pruebas.py` |
| How the suite is run | `uv run --locked pytest` |
| How the frontend suite is run | `npm --prefix frontend test` |
| How style is checked | `uv run --locked ruff check .` y `npm --prefix frontend run lint` |
| How frontend types are checked | `npm --prefix frontend run typecheck` |
| How the frontend is built | `npm --prefix frontend run build` |
| How the container is checked | `python3 scripts/probar_contenedor.py`, con Docker iniciado y el puerto 8000 libre |
| How repository security is checked | En GitHub: Gitleaks y CodeQL (`.github/workflows/seguridad.yml`, `.gitleaks.toml`), Dependabot (`.github/dependabot.yml`), Secret Scanning y Push Protection |
| What a skipped test owes | Motivo documentado |

Configurar y verificar la medición de cobertura antes
de evaluar el cumplimiento de los umbrales.

## Architecture conventions

- **Folder structure:** `app/`, `tests/`, `frontend/`,
  `scripts/` y `.github/`.
- **Layer separation:** API, diagnóstico, simulación,
  almacenamiento y dominio.
- **Error handling:** errores explícitos, sin ocultar fallos.
- **Naming:** snake_case y nombres expresivos.
- **Dependencies:** justificar nuevas dependencias.
- El diagnóstico debe estar aislado de FastAPI,
  del almacenamiento y del reloj del sistema.

## Code conventions

- Type hints en funciones públicas.
- Funciones puras en el módulo de diagnóstico.
- Dependencias externas aisladas del dominio.

## What NOT to do in this project

- No utilizar datos personales reales.
- No conectarse a bancos ni proveedores reales.
- No utilizar LLM ni aleatoriedad en el diagnóstico.
- No atribuir causas sin evidencia.
- No diagnosticar operaciones sin fallo.

## Domain glossary

- **Trace:** secuencia cronológica de eventos.
- **AM04:** fondos insuficientes.
- **AC01:** cuenta incorrecta.
- **AB05:** timeout.
- **Reversa:** evento de devolución del débito.
- **No concluyente:** evidencia insuficiente o contradictoria.
- **Evidencia de la recomendación:** IDs de las reversas
  posteriores al evento clave que respaldan la recomendación.

<!-- BEGIN DAW (managed by DAW — do not edit by hand) -->
# DAW — Dilux Agentic Workflow

This repo uses **DAW**: an agent-driven development pipeline with the phases
`CLASSIFY → DEFINE → PLAN → CODE → VERIFY → CLOSEOUT`.

Before answering, read `.daw/orchestrator.md` and run its Boot Sequence. It is a strict state
machine: it decides what you are allowed to do based on the phase recorded in `daw/tickets/<ID>/state.json`.

The project's own context — stack, architecture, domain — is elsewhere in this file. It lives here,
in `AGENTS.md`, and not in any one tool's file, on purpose: it is tool-agnostic and comes along
unchanged when the pipeline is ported to another agent.
<!-- END DAW -->
