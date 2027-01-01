import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  // La CSP bloquea los recursos incrustados como data: URI.
  build: { assetsInlineLimit: 0 },
  test: {
    environment: "jsdom",
    // Distinta de la zona de los datos, para detectar si la hora se convierte.
    env: { TZ: "UTC" },
    // Sin esto, estilos.test.ts recibe la hoja de estilos vacía.
    css: true,
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}"],
      exclude: ["src/main.tsx", "src/**/*.test.tsx"],
      reporter: ["text", "lcovonly"],
      thresholds: { lines: 80, branches: 80, functions: 80, statements: 80 },
    },
  },
});
