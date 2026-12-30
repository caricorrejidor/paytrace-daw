# Decisiones de implementación — FEAT-003

El ticket corre en modalidad `minimal`. Las decisiones técnicas las tomó Claude dentro de la
autorización escrita de la usuaria del 2026-12-30; ella no las revisó una por una.

| Decisión | Decidió | Fecha | Bloque |
|---|---|---|---|
| El test de exclusión de Ruff cubre `.daw/` y también `.claude/` | Claude, por delegación | 2026-12-30 | 1 |
| El test de los scripts de la pantalla exige los comandos exactos, no solo que existan | Claude, por delegación | 2026-12-30 | 1 |
| `.oxlintrc.json` tiene un comentario que remite al ADR-002; Oxlint lo admite, un lector de JSON estricto no | Claude, por delegación | 2026-12-30 | 1 |
| Ningún test detecta si se quita una regla de Oxlint: el cambio se ve en el diff | Claude, por delegación | 2026-12-30 | 1 |
