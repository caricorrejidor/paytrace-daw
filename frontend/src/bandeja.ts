import type { ResumenOperacion } from "./api";

/** Un filtro vacío no restringe la lista. */
export interface Filtros {
  estado: string;
  codigo: string;
}

export type Orden = "recientes" | "antiguas" | "id";

/** Filtra y ordena en una lista nueva, sin modificar la recibida. */
export function prepararBandeja(
  operaciones: ResumenOperacion[],
  { estado, codigo }: Filtros,
  orden: Orden,
): ResumenOperacion[] {
  return operaciones
    .filter(
      (operacion) =>
        (estado === "" || operacion.estado === estado) &&
        (codigo === "" || operacion.codigos_motivo.includes(codigo)),
    )
    .sort((a, b) => comparar(a, b, orden));
}

/** Estados y códigos presentes, sin repetir y en orden alfabético. */
export function opcionesDe(operaciones: ResumenOperacion[]): {
  estados: string[];
  codigos: string[];
} {
  return {
    estados: sinRepetir(operaciones.map(({ estado }) => estado)),
    codigos: sinRepetir(operaciones.flatMap(({ codigos_motivo }) => codigos_motivo)),
  };
}

function sinRepetir(textos: string[]): string[] {
  return [...new Set(textos)].sort((a, b) => a.localeCompare(b, "es"));
}

function comparar(a: ResumenOperacion, b: ResumenOperacion, orden: Orden): number {
  const porId = a.id.localeCompare(b.id, "es");
  if (orden === "id") return porId;

  if (a.momento === null || b.momento === null) {
    // Las operaciones sin fecha van al final en los dos órdenes.
    return Number(a.momento === null) - Number(b.momento === null) || porId;
  }
  const diferencia = Date.parse(a.momento) - Date.parse(b.momento);
  return (orden === "antiguas" ? diferencia : -diferencia) || porId;
}
