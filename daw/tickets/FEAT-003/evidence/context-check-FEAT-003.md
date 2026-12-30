1. La verificación de tipos está configurada, pero AGENTS.md no declara el comando.
   Evidencia: frontend/tsconfig.json — `"strict": true`; frontend/package.json — script `build`: `tsc && vite build`
   Resolución: este ticket agrega el comando de tipos y lo declara en AGENTS.md → Stack.
2. AGENTS.md anuncia "Ruff (por incorporar)": no hay configuración de linter en el repositorio.
   Resolución: este ticket incorpora los linters y actualiza esa línea.
