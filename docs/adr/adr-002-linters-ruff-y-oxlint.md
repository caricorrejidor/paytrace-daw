# ADR-002: Ruff y Oxlint como linters

| Field | Value |
|-------|-------|
| Date | 2026-12-30 |
| Ticket | FEAT-003 |
| Status | Accepted |

## Context
FEAT-003 suma un control de estilo para el servidor y la pantalla. `AGENTS.md` ya anunciaba Ruff para
Python. Para la pantalla no había linter, y el proyecto usa TypeScript 7.1.

## Options considered

### Option 1: ESLint con typescript-eslint
- **Pros:** es la opción más difundida y la que tiene más reglas.
- **Cons:** typescript-eslint 8.79 admite TypeScript hasta 6.0, así que no es compatible con la versión del proyecto; suma varias dependencias.

### Option 2: Biome
- **Pros:** una sola dependencia, con su propio analizador de TypeScript.
- **Cons:** también es formateador, y el proyecto no buscaba reformatear el código existente.

### Option 3: Oxlint
- **Pros:** una sola dependencia, no usa el paquete `typescript` e incluye reglas de React, accesibilidad y Vitest.
- **Cons:** tiene menos reglas que ESLint; los errores de tipos quedan a cargo de `tsc`.

## Decision
Se eligieron Ruff para Python y Oxlint para la pantalla. Oxlint funcionó con TypeScript 7 en una prueba
sobre el código actual y cubrió hooks de React y accesibilidad con una dependencia de desarrollo.

Se apagaron dos reglas de accesibilidad. `no-redundant-roles` contradice una decisión de FEAT-002:
Safari deja de anunciar una lista sin marcadores si no tiene `role`. `prefer-tag-over-role` pide
cambiar `<p role="status">` por `<output>`, que tiene el mismo significado para un lector de pantalla.

## Consequences
- Dos dependencias de desarrollo nuevas: `ruff` en `pyproject.toml` y `oxlint` en `frontend/package.json`.
- El estilo y los tipos se verifican por separado: Oxlint no reemplaza a `tsc`.
- No se verificó el formato del código: aplicarlo cambiaba 7 de 10 archivos de Python sin corregir defectos.
- El servidor no tiene verificación estática de tipos; queda como mejora posible.
