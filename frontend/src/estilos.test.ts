import { expect, test } from "vitest";
import contenido from "./estilos.css?raw";

const hoja = contenido.replace(/\/\*[\s\S]*?\*\//g, "");
// Cada bloque de primer nivel, sea un corte o una regla suelta.
const bloques = [...hoja.matchAll(/^(\S[^{]*?) \{[\s\S]*?^\}/gm)];

test("test_vista_unica_solo_debajo_de_1100_px", () => {
  expect(hoja).not.toBe("");

  const ocultanLaLista = bloques
    .filter(([bloque]) => /\.con-caso \.lista[^{}]*\{[^}]*display: none/.test(bloque))
    .map(([, encabezado]) => encabezado);

  expect(ocultanLaLista).toEqual(["@media (width < 1100px)"]);
});

test("test_sin_encabezados_se_ven_los_rotulos", () => {
  const sinEncabezados = bloques
    .map(([bloque]) => bloque)
    .filter((bloque) => /\bthead \{[^}]*(clip-path|display: none)/.test(bloque));

  expect(sinEncabezados).toHaveLength(1);
  expect(sinEncabezados[0]).toMatch(/\[data-rotulo\]::before \{[^}]*content: attr\(data-rotulo\)/);
});

test("test_texto_de_14_px_o_mas", () => {
  expect(hoja).not.toBe("");

  const tamanos = [...hoja.matchAll(/[\s;{]font(?:-size)?:\s*([^;}]+)/g)]
    .map(([, valor = ""]) => valor)
    .filter((valor) => valor !== "inherit");

  expect(tamanos.length).toBeGreaterThan(0);
  expect(tamanos.filter((valor) => !(enPx(valor) >= 14))).toEqual([]);
});

/** Primer tamaño del valor, que en `clamp` es el mínimo. Sin rem ni px, da NaN. */
function enPx(valor: string): number {
  const [, numero, unidad] = /([\d.]+)(rem|px)/.exec(valor) ?? [];
  return Number(numero) * (unidad === "rem" ? 16 : 1);
}
