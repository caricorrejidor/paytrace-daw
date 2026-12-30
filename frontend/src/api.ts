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

export function listarOperaciones(): Promise<ResumenOperacion[]> {
  return pedir("/api/operaciones");
}

export function consultarOperacion(id: string): Promise<Operacion> {
  return pedir(`/api/operacion?id=${encodeURIComponent(id)}`);
}

export function pedirDiagnostico(id: string): Promise<ResultadoDiagnostico> {
  return pedir(`/api/diagnostico?id=${encodeURIComponent(id)}`);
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
