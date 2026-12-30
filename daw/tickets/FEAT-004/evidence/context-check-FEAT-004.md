1. El CI compila la pantalla, pero AGENTS.md no declara ese comando.
   Evidencia: .github/workflows/ci.yml:103 — `npm run build`
   Agregar en AGENTS.md → Testing: `npm --prefix frontend run build`
   Resolución: propuesta para este ticket.
2. `.daw/config.yml` ejecuta solo la suite del servidor; AGENTS.md declara `scripts/pruebas.py` para las dos.
   Evidencia: .daw/config.yml:6 — `uv run --locked pytest …`
   Resolución: el hook de DAW impide que el agente edite ese archivo. El contenido propuesto está en
   .daw-work/config-propuesta.yml y lo aplica la usuaria antes de salir de CLASSIFY.
