import { expect, test } from "vitest";
import type { ResumenOperacion } from "./api";
import { opcionesDe, type Orden, prepararBandeja } from "./bandeja";

const SIN_FILTROS = { estado: "", codigo: "" };

function resumen(
  id: string,
  momento: string | null,
  estado = "fallida",
  codigos: string[] = [],
): ResumenOperacion {
  return { id, estado, momento, ultimo_evento: null, codigos_motivo: codigos };
}

function idsEnOrden(operaciones: ResumenOperacion[], orden: Orden): string[] {
  return prepararBandeja(operaciones, SIN_FILTROS, orden).map(({ id }) => id);
}

test("test_ordena_como_instantes", () => {
  // En UTC son las 13:00, las 11:00 y las 14:30: comparar los textos daría otro orden.
  const operaciones = [
    resumen("OP-0001", "2026-01-05T10:00:00-03:00"),
    resumen("OP-0002", "2026-01-05T11:00:00+00:00"),
    resumen("OP-0003", "2026-01-05T09:30:00-05:00"),
  ];

  expect(idsEnOrden(operaciones, "recientes")).toEqual(["OP-0003", "OP-0001", "OP-0002"]);
  expect(idsEnOrden(operaciones, "antiguas")).toEqual(["OP-0002", "OP-0001", "OP-0003"]);
});

test("test_ordena_por_id", () => {
  const operaciones = [
    resumen("OP-0003", "2026-01-05T10:00:00-03:00"),
    resumen("OP-0001", "2026-01-05T11:00:00-03:00"),
    resumen("OP-0002", "2026-01-05T09:00:00-03:00"),
  ];

  expect(idsEnOrden(operaciones, "id")).toEqual(["OP-0001", "OP-0002", "OP-0003"]);
  // La lista recibida no cambia.
  expect(operaciones.map(({ id }) => id)).toEqual(["OP-0003", "OP-0001", "OP-0002"]);
});

test("test_empate_se_ordena_por_id", () => {
  // Las dos primeras son el mismo instante, escrito en dos zonas.
  const operaciones = [
    resumen("OP-0003", "2026-01-05T12:00:00+00:00"),
    resumen("OP-0002", "2026-01-05T09:00:00-03:00"),
    resumen("OP-0001", "2026-01-05T10:00:00-03:00"),
  ];

  expect(idsEnOrden(operaciones, "recientes")).toEqual(["OP-0001", "OP-0002", "OP-0003"]);
  expect(idsEnOrden(operaciones, "antiguas")).toEqual(["OP-0002", "OP-0003", "OP-0001"]);
});

test("test_operacion_sin_fecha_va_al_final", () => {
  const operaciones = [
    resumen("OP-0002", null),
    resumen("OP-0001", null),
    resumen("OP-0003", "2026-01-05T09:00:00-03:00"),
    resumen("OP-0004", "2026-01-05T10:00:00-03:00"),
  ];

  expect(idsEnOrden(operaciones, "recientes")).toEqual([
    "OP-0004",
    "OP-0003",
    "OP-0001",
    "OP-0002",
  ]);
  expect(idsEnOrden(operaciones, "antiguas")).toEqual([
    "OP-0003",
    "OP-0004",
    "OP-0001",
    "OP-0002",
  ]);
});

test("test_opciones_salen_de_los_datos", () => {
  const operaciones = [
    resumen("OP-0001", null, "OK"),
    resumen("OP-0002", null, "fallida", ["AM04"]),
    resumen("OP-0003", null, "fallida", ["AC01", "AB05"]),
    resumen("OP-0004", null, "fallida", ["AM04", "AC01"]),
  ];

  expect(opcionesDe(operaciones)).toEqual({
    estados: ["fallida", "OK"],
    codigos: ["AB05", "AC01", "AM04"],
  });
  expect(opcionesDe([])).toEqual({ estados: [], codigos: [] });
});
