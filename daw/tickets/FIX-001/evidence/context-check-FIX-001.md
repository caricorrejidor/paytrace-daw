# /daw-context-check — FIX-001: 1 diferencia, no incorporada

1. La verificación de tipos está configurada, pero AGENTS.md no la declara.
   - Evidencia: frontend/tsconfig.json:9 — `"strict": true`
   - Línea propuesta para Stack: `Typecheck: npm --prefix frontend exec tsc -- --noEmit`
   - Decisión de la usuaria (2026-12-30): no modificar AGENTS.md en este ticket. Por eso tampoco se agrega el marcador `daw:declined`.
