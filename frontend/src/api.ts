export interface ResumenOperacion {
  id: string;
  estado: string;
  momento: string | null;
  ultimo_evento: string | null;
  codigos_motivo: string[];
}

export interface Evento {
  id: string;
  tipo: string;
  codigo_motivo: string | null;
  momento: string;
  emisor: string;
}

export interface Operacion {
  id: string;
  estado: string;
  trace: Evento[];
}

export interface Diagnostico {
  causa: string;
  eventos_citados: string[];
  recomendacion: string;
  evidencia_recomendacion: string[];
}

export interface ResultadoDiagnostico {
  diagnostico: Diagnostico | null;
  aviso: string | null;
}

/** Un pedido a la API: sin hacer (null), en curso, con error o con su respuesta. */
export type Pedido<T> =
  | null
  | { fase: "cargando" }
  | { fase: "error"; error: unknown }
  | { fase: "listo"; datos: T };

export const ERROR_GENERICO = "No se pudo completar la consulta. Intentá de nuevo";

/** La API rechazó el ID; `message` es el texto que ella devolvió. */
export class IdRechazadoError extends Error {}

/** Rechaza la lista completa si alguna operación no tiene el formato esperado. */
export async function listarOperaciones(): Promise<ResumenOperacion[]> {
  const respuesta = await pedir<unknown>("/api/operaciones");
  if (!Array.isArray(respuesta) || !respuesta.every(esResumenOperacion)) {
    throw new Error("La lista de operaciones no tiene el formato esperado");
  }
  return respuesta;
}

export function consultarOperacion(id: string): Promise<Operacion> {
  return pedir(`/api/operacion?id=${encodeURIComponent(id)}`);
}

export function pedirDiagnostico(id: string): Promise<ResultadoDiagnostico> {
  return pedir(`/api/diagnostico?id=${encodeURIComponent(id)}`);
}

/** Comprueba el formato, no los valores: un estado o un código nuevos son válidos. */
function esResumenOperacion(valor: unknown): valor is ResumenOperacion {
  if (typeof valor !== "object" || valor === null) return false;
  const campos: { [campo in keyof ResumenOperacion]?: unknown } = valor;
  return (
    esTexto(campos.id) &&
    esTexto(campos.estado) &&
    (campos.momento === null || esFechaConZona(campos.momento)) &&
    (campos.ultimo_evento === null || esTexto(campos.ultimo_evento)) &&
    Array.isArray(campos.codigos_motivo) &&
    campos.codigos_motivo.every(esTexto)
  );
}

function esTexto(valor: unknown): valor is string {
  return typeof valor === "string";
}

const FECHA_CON_ZONA = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$/;

/** El formato no alcanza, porque admite un mes 13; `Date.parse` tampoco, porque admite "1". */
function esFechaConZona(valor: unknown): boolean {
  return esTexto(valor) && FECHA_CON_ZONA.test(valor) && !Number.isNaN(Date.parse(valor));
}

async function pedir<T>(url: string): Promise<T> {
  const respuesta = await fetch(url);
  if (respuesta.status === 404 || respuesta.status === 422) {
    const { detail }: { detail: unknown } = await respuesta.json();
    if (typeof detail === "string") throw new IdRechazadoError(detail);
  }
  if (!respuesta.ok) throw new Error(`Respuesta inesperada: ${respuesta.status}`);
  return respuesta.json();
}
