import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";

const ID_INVALIDO = "Ingresá un ID con formato OP-0000";
const NO_ENCONTRADA = "Operación no encontrada";
const ERROR_GENERICO = "No se pudo completar la consulta. Intentá de nuevo";
const SIN_FALLO = "La operación no tiene un fallo para investigar";
const NO_CUBIERTO = "Caso no cubierto: esta versión todavía no lo diagnostica";

type DatosEvento = [
  id: string,
  hora: string,
  tipo: string,
  emisor: string,
  codigo?: string,
];

function operacion(id: string, estado: string, eventos: DatosEvento[]) {
  const trace = eventos.map(([idEvento, hora, tipo, emisor, codigo]) => ({
    id: idEvento,
    tipo,
    codigo_motivo: codigo ?? null,
    momento: `2026-01-05T${hora}-03:00`,
    emisor,
  }));
  return { id, estado, trace };
}

const OPERACIONES = [
  operacion("OP-0001", "fallida", [
    ["EV-0101", "09:15:00", "orden enviada", "origen"],
    ["EV-0102", "09:15:01", "rechazo en origen", "origen", "AM04"],
  ]),
  operacion("OP-0002", "OK", [
    ["EV-0201", "10:30:00", "orden enviada", "origen"],
    ["EV-0202", "10:30:01", "débito en origen", "origen"],
    ["EV-0203", "10:30:03", "aceptación del proveedor", "proveedor"],
    ["EV-0204", "10:30:06", "acreditación en destino", "banco destino"],
  ]),
  operacion("OP-0003", "fallida", [
    ["EV-0301", "11:45:00", "orden enviada", "origen"],
    ["EV-0302", "11:45:01", "débito en origen", "origen"],
    ["EV-0303", "11:45:02", "rechazo en origen", "origen", "AM04"],
  ]),
  operacion("OP-0004", "fallida", [
    ["EV-0401", "14:20:00", "orden enviada", "origen"],
    ["EV-0402", "14:20:01", "débito en origen", "origen"],
    ["EV-0403", "14:20:12", "reversa del débito", "origen"],
  ]),
  operacion("OP-0005", "fallida", [
    ["EV-0501", "16:05:00", "orden enviada", "origen"],
    ["EV-0502", "16:05:01", "débito en origen", "origen"],
    ["EV-0503", "16:05:04", "rechazo del banco destino", "banco destino", "AC01"],
    ["EV-0504", "16:05:09", "reversa del débito", "origen"],
  ]),
];

function resumen(
  id: string,
  estado: string,
  momento: string | null,
  ultimoEvento: string | null,
  codigos: string[] = [],
) {
  return { id, estado, momento, ultimo_evento: ultimoEvento, codigos_motivo: codigos };
}

const RESUMENES = [
  resumen("OP-0001", "fallida", "2026-01-05T09:15:00-03:00", "rechazo en origen", ["AM04"]),
  resumen("OP-0002", "OK", "2026-01-05T10:30:00-03:00", "acreditación en destino"),
  resumen("OP-0003", "fallida", "2026-01-05T11:45:00-03:00", "rechazo en origen", ["AM04"]),
  resumen("OP-0004", "fallida", "2026-01-05T14:20:00-03:00", "reversa del débito"),
  resumen("OP-0005", "fallida", "2026-01-05T16:05:00-03:00", "reversa del débito", ["AC01"]),
];

function diagnostico(causa: string, citados: string[], recomendacion: string) {
  return {
    diagnostico: {
      causa,
      eventos_citados: citados,
      recomendacion,
      evidencia_recomendacion: [],
    },
    aviso: null,
  };
}

const DIAGNOSTICOS: Record<string, unknown> = {
  "OP-0001": diagnostico(
    "fondos insuficientes",
    ["EV-0102"],
    "Avisar al cliente que no tenía saldo. No se debitó nada",
  ),
  "OP-0002": { diagnostico: null, aviso: SIN_FALLO },
  "OP-0003": diagnostico(
    "no concluyente",
    ["EV-0302", "EV-0303"],
    "Evidencia contradictoria: revisar manualmente los eventos citados",
  ),
  "OP-0004": diagnostico(
    "no concluyente",
    [],
    "Pedir los logs del proveedor desde el último evento conocido",
  ),
  "OP-0005": { diagnostico: null, aviso: NO_CUBIERTO },
};

function json(cuerpo: unknown, status = 200): Response {
  return new Response(JSON.stringify(cuerpo), { status });
}

/** Responde como la API real: ver tests/test_api.py. */
function responder(url: string): Response {
  const { pathname, searchParams } = new URL(url, "http://127.0.0.1:8000");
  if (pathname === "/api/operaciones") {
    return json(RESUMENES);
  }
  const id = searchParams.get("id") ?? "";
  if (["", "op1", "op-0001", "OP-0001&x=1"].includes(id)) {
    return json({ detail: ID_INVALIDO }, 422);
  }
  const encontrada = OPERACIONES.find((o) => o.id === id);
  if (!encontrada) return json({ detail: NO_ENCONTRADA }, 404);
  if (pathname === "/api/operacion") return json(encontrada);
  if (pathname === "/api/diagnostico") return json(DIAGNOSTICOS[id]);
  throw new Error(`Ruta inesperada: ${url}`);
}

const api = vi.fn<(url: string) => Promise<Response>>();

/** Deja en espera los pedidos a una URL hasta que el test los responda. */
function demorar(url: string): () => void {
  let soltar = () => {};
  const espera = new Promise<void>((resolver) => {
    soltar = resolver;
  });
  const anterior = api.getMockImplementation();
  api.mockImplementation(async (pedida) => {
    if (pedida === url) await espera;
    return anterior ? anterior(pedida) : responder(pedida);
  });
  return soltar;
}

/** Cambia la respuesta de los pedidos a una ruta. */
function reemplazar(ruta: string, respuesta: () => Response) {
  api.mockImplementation(async (url) =>
    url.startsWith(ruta) ? respuesta() : responder(url),
  );
}

const sinConexion = (): Response => {
  throw new TypeError("Failed to fetch");
};

beforeEach(() => {
  api.mockReset();
  api.mockImplementation(async (url) => responder(url));
  vi.stubGlobal("fetch", api);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function buscar(texto: string) {
  fireEvent.change(screen.getByRole("textbox", { name: "ID de la operación" }), {
    target: { value: texto },
  });
  fireEvent.click(screen.getByRole("button", { name: "Buscar" }));
}

async function elegir(id: string) {
  fireEvent.click(await screen.findByRole("button", { name: id }));
}

function verLista() {
  return screen.findByRole("table", { name: "Operaciones" });
}

function encabezados(): (string | null)[] {
  return screen.getAllByRole("columnheader").map((celda) => celda.textContent);
}

/** Textos de cada fila: el ID, el inicio y las demás columnas. */
function filas(): (string | null)[][] {
  const [, ...cuerpo] = screen.getAllByRole("row");
  return cuerpo.map((fila) =>
    [
      ...within(fila).getByRole("rowheader").children,
      ...within(fila).getAllByRole("cell"),
    ].map((parte) => parte.textContent),
  );
}

function idsDeLaLista() {
  return filas().map(([id]) => id);
}

function control(nombre: string) {
  return screen.getByRole<HTMLSelectElement>("combobox", { name: nombre });
}

/** Elige una opción por el texto que ve el analista. */
function elegirOpcion(nombre: string, texto: string) {
  const opcion = within(control(nombre)).getByRole<HTMLOptionElement>("option", {
    name: texto,
  });
  fireEvent.change(control(nombre), { target: { value: opcion.value } });
}

function opcionElegida(nombre: string) {
  return control(nombre).selectedOptions[0]?.textContent;
}

function verOperacion(id: string) {
  return screen.findByRole("heading", { name: `Operación ${id}` });
}

function pedirDiagnostico() {
  fireEvent.click(screen.getByRole("button", { name: "Pedir diagnóstico" }));
}

async function diagnosticar(id: string) {
  await elegir(id);
  await verOperacion(id);
  pedirDiagnostico();
}

function verCausa() {
  return screen.findByRole("heading", { name: /^Causa: / });
}

function eventosDelTrace(): HTMLElement[] {
  return within(screen.getByRole("list", { name: "Recorrido por emisor" })).getAllByRole(
    "listitem",
  );
}

/** IDs de los eventos señalados en el trace. */
function eventosSenalados(): string[] {
  return eventosDelTrace()
    .filter((evento) => within(evento).queryByText("(evento citado)") !== null)
    .map((evento) => evento.id);
}

function campo(nombre: string): HTMLElement {
  const valor = screen.getByText(nombre, { selector: "dt" }).nextElementSibling;
  if (!(valor instanceof HTMLElement)) throw new Error(`Falta el valor de ${nombre}`);
  return valor;
}

function enlacesDe(nombre: string): (string | null)[] {
  return within(campo(nombre))
    .getAllByRole("link")
    .map((enlace) => enlace.textContent);
}

function ficha(): string | null | undefined {
  return screen.getByText("5 de enero de 2026").parentElement?.textContent;
}

function esperarSinOperacion() {
  expect(screen.queryByRole("heading", { name: /OP-/ })).toBeNull();
  expect(screen.queryByRole("list", { name: "Recorrido por emisor" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Pedir diagnóstico" })).toBeNull();
}

function esperarSinDiagnostico() {
  expect(screen.queryByRole("heading", { name: /^Causa/ })).toBeNull();
  expect(screen.queryAllByRole("term")).toEqual([]);
  expect(screen.queryAllByRole("link")).toEqual([]);
  expect(screen.queryByText("(evento citado)")).toBeNull();
  expect(document.querySelector("mark")).toBeNull();
}

/** El aviso reemplaza a todo el bloque, con el texto exacto de la API. */
async function esperarAviso(aviso: string, titulo: string) {
  await screen.findByRole("heading", { name: titulo });
  const bloque = screen.getByRole("region", { name: "Diagnóstico" });
  expect(bloque.textContent).toBe(aviso);
  esperarSinDiagnostico();
}

/** El error ocupa el lugar de la lista. El caso va en la comparación para saber cuál falló. */
async function esperarErrorDeLaLista(caso: string) {
  await waitFor(() =>
    expect({
      caso,
      mensaje: screen.queryByRole("alert")?.textContent,
      tablas: screen.queryAllByRole("table").length,
      filtros: screen.queryAllByRole("combobox").length,
    }).toEqual({
      caso,
      mensaje: `${ERROR_GENERICO}. Recargá la página para volver a cargar la lista`,
      tablas: 0,
      filtros: 0,
    }),
  );
}

test("test_muestra_lista_con_estados", async () => {
  render(<App />);

  const tabla = await verLista();
  expect(encabezados()).toEqual([
    "Operación",
    "Último evento",
    "Códigos en el recorrido",
    "Estado",
  ]);
  expect(tabla.querySelector(".solo-lector")).toBeNull();
  // Son todos los textos de la tabla: la causa no aparece.
  expect(filas()).toEqual([
    ["OP-0005", "Inicio 05/01/2026 16:05", "reversa del débito", "AC01", "fallida"],
    ["OP-0004", "Inicio 05/01/2026 14:20", "reversa del débito", "Sin código", "fallida"],
    ["OP-0003", "Inicio 05/01/2026 11:45", "rechazo en origen", "AM04", "fallida"],
    ["OP-0002", "Inicio 05/01/2026 10:30", "acreditación en destino", "Sin código", "OK"],
    ["OP-0001", "Inicio 05/01/2026 09:15", "rechazo en origen", "AM04", "fallida"],
  ]);
  expect(opcionElegida("Ordenar por")).toBe("Inicio más reciente primero");
  expect(tabla.querySelector("time")?.dateTime).toBe("2026-01-05T16:05:00-03:00");
  esperarSinOperacion();
});

test("test_varios_codigos_o_ninguno", async () => {
  const operaciones = [
    resumen("OP-0001", "fallida", "2026-01-05T09:15:00-03:00", "rechazo en origen", [
      "AC01",
      "AB05",
    ]),
    resumen("OP-0002", "fallida", null, null),
  ];
  reemplazar("/api/operaciones", () => json(operaciones));
  render(<App />);
  await verLista();

  expect(filas()).toEqual([
    ["OP-0001", "Inicio 05/01/2026 09:15", "rechazo en origen", "AC01, AB05", "fallida"],
    ["OP-0002", "Sin eventos", "Sin eventos", "Sin código", "fallida"],
  ]);
});

test("test_rotulos_del_inicio_y_de_los_codigos", async () => {
  const conReversa = resumen(
    "OP-0005",
    "fallida",
    "2026-01-05T16:05:00-03:00",
    "reversa del débito",
    ["AC01"],
  );
  const sinFecha = resumen("OP-0006", "fallida", null, null);
  reemplazar("/api/operaciones", () => json([conReversa, sinFecha]));
  render(<App />);
  await verLista();

  expect(filas().map(([, inicio]) => inicio)).toEqual([
    "Inicio 05/01/2026 16:05",
    "Sin eventos",
  ]);
  expect(encabezados()).toEqual([
    "Operación",
    "Último evento",
    "Códigos en el recorrido",
    "Estado",
  ]);
  // En pantallas angostas, el rótulo reemplaza al encabezado de la columna.
  const [, fila] = screen.getAllByRole("row");
  const rotulos = within(fila!)
    .getAllByRole("cell")
    .map((celda) => [celda.dataset.rotulo, celda.textContent]);
  expect(rotulos).toEqual([
    ["Último evento", "reversa del débito"],
    ["Códigos en el recorrido", "AC01"],
    [undefined, "fallida"],
  ]);
});

test("test_filtra_por_estado", async () => {
  render(<App />);
  await verLista();

  elegirOpcion("Estado", "OK");

  expect(idsDeLaLista()).toEqual(["OP-0002"]);
  const aviso = screen.getByText("Mostrando 1 de 5 operaciones");
  expect(aviso.role).toBe("status");
  expect(aviso.classList.contains("solo-lector")).toBe(false);

  elegirOpcion("Estado", "Todos");
  expect(idsDeLaLista()).toHaveLength(5);
});

test("test_filtra_por_codigo", async () => {
  const conDosCodigos = resumen(
    "OP-0006",
    "fallida",
    "2026-01-05T17:00:00-03:00",
    "rechazo en origen",
    ["AC01", "AB05"],
  );
  reemplazar("/api/operaciones", () => json([...RESUMENES, conDosCodigos]));
  render(<App />);
  await verLista();

  elegirOpcion("Código de motivo", "AM04");
  expect(idsDeLaLista()).toEqual(["OP-0003", "OP-0001"]);
  elegirOpcion("Código de motivo", "AC01");
  expect(idsDeLaLista()).toEqual(["OP-0006", "OP-0005"]);
  elegirOpcion("Código de motivo", "AB05");
  expect(idsDeLaLista()).toEqual(["OP-0006"]);
});

test("test_filtros_sin_resultados_y_quitarlos", async () => {
  render(<App />);
  await verLista();
  expect(screen.queryByRole("button", { name: "Quitar filtros" })).toBeNull();

  elegirOpcion("Ordenar por", "Inicio más antiguo primero");
  elegirOpcion("Estado", "OK");
  elegirOpcion("Código de motivo", "AM04");

  const aviso = screen.getByText("Ninguna operación coincide con los filtros");
  expect(aviso.role).toBe("status");
  expect(aviso.classList.contains("solo-lector")).toBe(false);
  expect(screen.queryByRole("table")).toBeNull();

  fireEvent.click(screen.getByRole("button", { name: "Quitar filtros" }));

  expect(idsDeLaLista()).toEqual(["OP-0001", "OP-0002", "OP-0003", "OP-0004", "OP-0005"]);
  expect(opcionElegida("Estado")).toBe("Todos");
  expect(opcionElegida("Código de motivo")).toBe("Todos");
  expect(opcionElegida("Ordenar por")).toBe("Inicio más antiguo primero");
  expect(document.activeElement).toBe(screen.getByRole("heading", { name: "Operaciones" }));
  expect(screen.queryByRole("button", { name: "Quitar filtros" })).toBeNull();

  // Elegidos al revés, un filtro tampoco borra al otro.
  elegirOpcion("Código de motivo", "AM04");
  elegirOpcion("Estado", "OK");
  expect(screen.getByText("Ninguna operación coincide con los filtros")).toBeTruthy();
});

test("test_lista_vacia_no_culpa_a_los_filtros", async () => {
  reemplazar("/api/operaciones", () => json([]));
  render(<App />);

  expect(await screen.findByText("Mostrando 0 de 0 operaciones")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Quitar filtros" })).toBeNull();
  expect(screen.queryByRole("table")).toBeNull();
});

test("test_cambia_el_orden", async () => {
  const operaciones = [
    resumen("OP-0001", "OK", "2026-01-05T12:00:00-03:00", "orden enviada"),
    resumen("OP-0002", "OK", "2026-01-05T09:00:00-03:00", "orden enviada"),
    resumen("OP-0003", "OK", "2026-01-05T15:00:00-03:00", "orden enviada"),
  ];
  reemplazar("/api/operaciones", () => json(operaciones));
  render(<App />);
  await verLista();

  elegirOpcion("Ordenar por", "Inicio más antiguo primero");
  expect(idsDeLaLista()).toEqual(["OP-0002", "OP-0001", "OP-0003"]);
  elegirOpcion("Ordenar por", "ID");
  expect(idsDeLaLista()).toEqual(["OP-0001", "OP-0002", "OP-0003"]);
  elegirOpcion("Ordenar por", "Inicio más reciente primero");
  expect(idsDeLaLista()).toEqual(["OP-0003", "OP-0001", "OP-0002"]);
});

test("test_ordena_por_inicio", async () => {
  // OP-0001 y OP-0002 empiezan en el mismo instante: decide el ID.
  const operaciones = [
    resumen("OP-0002", "OK", "2026-01-05T12:00:00-03:00", "orden enviada"),
    resumen("OP-0001", "OK", "2026-01-05T12:00:00-03:00", "orden enviada"),
    resumen("OP-0003", "OK", "2026-01-05T15:00:00-03:00", "orden enviada"),
  ];
  reemplazar("/api/operaciones", () => json(operaciones));
  render(<App />);
  await verLista();

  const opciones = within(control("Ordenar por")).getAllByRole("option");
  expect(opciones.map((opcion) => opcion.textContent)).toEqual([
    "Inicio más reciente primero",
    "Inicio más antiguo primero",
    "ID",
  ]);
  expect(opcionElegida("Ordenar por")).toBe("Inicio más reciente primero");
  expect(idsDeLaLista()).toEqual(["OP-0003", "OP-0001", "OP-0002"]);

  elegirOpcion("Ordenar por", "Inicio más antiguo primero");
  expect(idsDeLaLista()).toEqual(["OP-0001", "OP-0002", "OP-0003"]);
});

test("test_buscar_una_operacion_filtrada", async () => {
  render(<App />);
  await verLista();
  elegirOpcion("Estado", "OK");

  buscar("OP-0001");
  await verOperacion("OP-0001");

  expect(eventosDelTrace()).toHaveLength(2);
  expect(opcionElegida("Estado")).toBe("OK");
  expect(idsDeLaLista()).toEqual(["OP-0002"]);
});

test("test_volver_conserva_filtros_y_orden", async () => {
  render(<App />);
  await verLista();
  elegirOpcion("Código de motivo", "AM04");
  elegirOpcion("Ordenar por", "Inicio más antiguo primero");

  await elegir("OP-0001");
  await verOperacion("OP-0001");
  fireEvent.click(screen.getByRole("button", { name: "Volver a operaciones" }));

  esperarSinOperacion();
  expect(opcionElegida("Código de motivo")).toBe("AM04");
  expect(opcionElegida("Ordenar por")).toBe("Inicio más antiguo primero");
  expect(idsDeLaLista()).toEqual(["OP-0001", "OP-0003"]);
});

test("test_consulta_por_busqueda_y_por_lista", async () => {
  render(<App />);
  const boton = await screen.findByRole("button", { name: "OP-0002" });

  buscar("OP-0001");
  await verOperacion("OP-0001");
  const detalle = screen.getByRole("region", { name: "Detalle" });
  expect(within(detalle).getByText("fallida")).toBeTruthy();
  expect(eventosDelTrace()).toHaveLength(2);
  expect(screen.getByRole("button", { current: true }).textContent).toBe("OP-0001");
  esperarSinDiagnostico();

  fireEvent.click(boton);
  await verOperacion("OP-0002");
  expect(within(detalle).getByText("OK")).toBeTruthy();
  expect(eventosDelTrace()).toHaveLength(4);
  expect(screen.getByRole("button", { current: true }).textContent).toBe("OP-0002");
  esperarSinDiagnostico();

  // El diagnóstico no se pide solo.
  expect(api.mock.calls.map(([url]) => url)).toEqual([
    "/api/operaciones",
    "/api/operacion?id=OP-0001",
    "/api/operacion?id=OP-0002",
  ]);
});

test("test_cambiar_de_operacion_borra_el_diagnostico", async () => {
  render(<App />);
  await diagnosticar("OP-0001");
  await verCausa();

  await elegir("OP-0002");
  await verOperacion("OP-0002");
  esperarSinDiagnostico();
  // La operación nueva todavía se puede diagnosticar.
  const boton = screen.getByRole("button", { name: "Pedir diagnóstico" });
  expect(boton.getAttribute("aria-disabled")).toBe("false");
});

test("test_elegir_en_la_lista_vacia_el_buscador", async () => {
  render(<App />);
  const campo = screen.getByRole<HTMLInputElement>("textbox", {
    name: "ID de la operación",
  });

  // Al buscar, el texto se conserva para poder corregirlo.
  buscar("OP-9999");
  await screen.findByRole("alert");
  expect(campo.value).toBe("OP-9999");

  await elegir("OP-0005");
  await verOperacion("OP-0005");
  expect(campo.value).toBe("");
});

test("test_muestra_la_evidencia_de_la_recomendacion", async () => {
  const conEvidencia = {
    diagnostico: {
      causa: "cuenta incorrecta",
      eventos_citados: ["EV-0503"],
      recomendacion: "Pedir los datos correctos",
      evidencia_recomendacion: ["EV-0504"],
    },
    aviso: null,
  };
  reemplazar("/api/diagnostico", () => json(conEvidencia));
  render(<App />);
  await diagnosticar("OP-0005");
  await verCausa();

  expect(enlacesDe("Evidencia de la recomendación")).toEqual(["EV-0504"]);
  // Respalda la recomendación, pero no es un evento citado.
  expect(eventosSenalados()).toEqual(["EV-0503"]);
});

test("test_carga_de_la_lista_se_anuncia", async () => {
  render(<App />);
  const anuncio = screen.getByText("Cargando las operaciones…");
  expect(anuncio.role).toBe("status");

  await screen.findByRole("table", { name: "Operaciones" });
  expect(anuncio.isConnected).toBe(true);
  expect(anuncio.textContent).toBe("Mostrando 5 de 5 operaciones");
});

test("test_campo_limita_a_20_caracteres", () => {
  render(<App />);
  const campo = screen.getByRole("textbox", { name: "ID de la operación" });
  expect(campo.getAttribute("maxlength")).toBe("20");
});

test("test_no_encontrada_muestra_mensaje", async () => {
  render(<App />);
  await elegir("OP-0001");
  await verOperacion("OP-0001");

  buscar("OP-9999");

  expect((await screen.findByRole("alert")).textContent).toBe(NO_ENCONTRADA);
  esperarSinOperacion();
  expect(screen.queryByRole("button", { current: true })).toBeNull();
});

test("test_id_invalido_o_vacio_muestra_mensaje", async () => {
  render(<App />);

  // El último comprueba que el texto viaja codificado, como un solo parámetro.
  for (const texto of ["op1", "op-0001", "", "OP-0001&x=1"]) {
    await elegir("OP-0001");
    await verOperacion("OP-0001");
    expect(screen.queryByRole("alert")).toBeNull();

    buscar(texto);

    const alerta = await screen.findByRole("alert");
    expect(alerta.textContent).toBe(ID_INVALIDO);
    const campo = screen.getByRole("textbox", { name: "ID de la operación" });
    expect(campo.getAttribute("aria-invalid")).toBe("true");
    expect(campo.getAttribute("aria-describedby")).toBe(alerta.id);
    expect(screen.queryByText(NO_ENCONTRADA)).toBeNull();
    esperarSinOperacion();
  }
});

test("test_trace_muestra_eventos_y_datos", async () => {
  render(<App />);
  await elegir("OP-0005");
  await verOperacion("OP-0005");

  const esperados = [
    ["EV-0501", "16:05:00", "orden enviada", "origen"],
    ["EV-0502", "16:05:01", "débito en origen", "origen"],
    ["EV-0503", "16:05:04", "rechazo del banco destino", "banco destino", "AC01"],
    ["EV-0504", "16:05:09", "reversa del débito", "origen"],
  ];
  const eventos = eventosDelTrace();
  expect(eventos).toHaveLength(esperados.length);
  eventos.forEach((evento, i) => {
    for (const dato of esperados[i] ?? []) {
      expect(within(evento).getByText(dato)).toBeTruthy();
    }
  });
  const recorrido = screen.getByRole("list", { name: "Recorrido por emisor" });
  expect(within(recorrido).getAllByText("AC01")).toHaveLength(1);
  expect(ficha()).toBe("5 de enero de 2026 · 4 eventos en 9 s");
});

test("test_trace_vacio_se_indica", async () => {
  const vacia = () => json({ id: "OP-0001", estado: "fallida", trace: [] });
  reemplazar("/api/operacion?", vacia);
  render(<App />);
  await elegir("OP-0001");
  const titulo = await verOperacion("OP-0001");

  // La ficha, y los tres carriles.
  expect(titulo.parentElement?.textContent).toBe("Operación OP-0001fallidaSin eventos");
  expect(screen.getAllByText("Sin eventos")).toHaveLength(4);
});

test("test_diagnostico_muestra_cuatro_campos", async () => {
  render(<App />);

  await diagnosticar("OP-0001");
  expect((await verCausa()).textContent).toBe("Causa: fondos insuficientes");
  expect(screen.getAllByRole("term").map((t) => t.textContent)).toEqual([
    "Recomendación",
    "Eventos citados",
    "Evidencia de la recomendación",
  ]);
  expect(campo("Recomendación").textContent).toBe(
    "Avisar al cliente que no tenía saldo. No se debitó nada",
  );
  expect(enlacesDe("Eventos citados")).toEqual(["EV-0102"]);
  expect(campo("Evidencia de la recomendación").textContent).toBe("Sin eventos");

  await diagnosticar("OP-0003");
  expect((await verCausa()).textContent).toBe("Causa: no concluyente");
  expect(campo("Recomendación").textContent).toBe(
    "Evidencia contradictoria: revisar manualmente los eventos citados",
  );
  expect(enlacesDe("Eventos citados")).toEqual(["EV-0302", "EV-0303"]);
  expect(campo("Evidencia de la recomendación").textContent).toBe("Sin eventos");

  await diagnosticar("OP-0004");
  expect((await verCausa()).textContent).toBe("Causa: no concluyente");
  expect(campo("Recomendación").textContent).toBe(
    "Pedir los logs del proveedor desde el último evento conocido",
  );
  expect(campo("Eventos citados").textContent).toBe("Sin eventos");
  expect(campo("Evidencia de la recomendación").textContent).toBe("Sin eventos");
});

test("test_senala_solo_los_eventos_citados", async () => {
  render(<App />);
  const citadosPorOperacion = {
    "OP-0001": ["EV-0102"],
    "OP-0003": ["EV-0302", "EV-0303"],
    "OP-0004": [],
  };

  for (const [id, esperados] of Object.entries(citadosPorOperacion)) {
    await elegir(id);
    await verOperacion(id);
    esperarSinDiagnostico();

    pedirDiagnostico();
    await verCausa();
    expect(eventosSenalados()).toEqual(esperados);
    expect(document.querySelectorAll("mark")).toHaveLength(esperados.length);
  }
});

test("test_aviso_operacion_ok", async () => {
  render(<App />);
  await diagnosticar("OP-0002");

  await esperarAviso(SIN_FALLO, SIN_FALLO);
  // El recorrido sigue completo, hasta la acreditación que explica el aviso.
  expect(eventosDelTrace().map((evento) => evento.id)).toEqual([
    "EV-0201",
    "EV-0202",
    "EV-0203",
    "EV-0204",
  ]);
});

test("test_aviso_caso_no_cubierto", async () => {
  render(<App />);
  await diagnosticar("OP-0005");

  await esperarAviso(NO_CUBIERTO, "Caso no cubierto:");
  // Sin diagnóstico, el código de rechazo sigue a la vista para investigar a mano.
  const rechazo = eventosDelTrace().find((evento) => evento.id === "EV-0503");
  expect(rechazo?.textContent).toContain("AC01");
});

test("test_rotulo_datos_simulados", async () => {
  const rotulo = "Datos simulados: ninguna operación ni persona es real";
  render(<App />);
  expect(screen.getByText(rotulo)).toBeTruthy();

  // Acompaña a la bandeja con todos sus datos.
  await verLista();
  expect(encabezados()).toContain("Último evento");
  expect(screen.getByText(rotulo)).toBeTruthy();

  await diagnosticar("OP-0001");
  await verCausa();
  expect(screen.getByText(rotulo)).toBeTruthy();
});

test("test_error_de_conexion_muestra_mensaje", async () => {
  render(<App />);
  const fallas = [
    sinConexion,
    () => new Response("Internal Server Error", { status: 500 }),
    () => json({ detail: [{ msg: "formato inesperado" }] }, 422),
  ];

  for (const falla of fallas) {
    api.mockImplementation(async (url) => responder(url));
    await elegir("OP-0001");
    await verOperacion("OP-0001");

    reemplazar("/api/operacion?", falla);
    buscar("OP-0002");

    expect((await screen.findByRole("alert")).textContent).toBe(ERROR_GENERICO);
    esperarSinOperacion();
    // Sin estas clases, la lista y el error quedan a la vista en todos los anchos.
    expect(screen.getByRole("main").className).not.toMatch(/-caso/);
  }
});

test("test_error_al_cargar_la_lista", async () => {
  reemplazar("/api/operaciones", sinConexion);
  render(<App />);

  const alerta = await screen.findByRole("alert");
  expect(alerta.textContent).toContain(ERROR_GENERICO);
  expect(alerta.textContent).toMatch(/recargá la página/i);
  expect(screen.queryAllByRole("combobox")).toEqual([]);
  expect(screen.queryByRole("table")).toBeNull();

  // La búsqueda sigue disponible.
  buscar("OP-0001");
  await verOperacion("OP-0001");

  // Al recargar con conexión, aparecen los filtros y la tabla.
  cleanup();
  api.mockImplementation(async (url) => responder(url));
  render(<App />);
  await verLista();
  expect(screen.getAllByRole("combobox")).toHaveLength(3);
});

test("test_lista_con_formato_invalido_muestra_error", async () => {
  const valida = resumen("OP-0001", "fallida", "2026-01-05T09:15:00-03:00", "orden enviada", [
    "AM04",
  ]);
  // Un campo en undefined no viaja en el JSON: es un campo que falta.
  const con = (cambio: Record<string, unknown>) => () => json([{ ...valida, ...cambio }]);
  const casos: Record<string, () => Response> = {
    "sin codigos_motivo": con({ codigos_motivo: undefined }),
    "sin id": con({ id: undefined }),
    "sin estado": con({ estado: undefined }),
    "sin momento": con({ momento: undefined }),
    "sin ultimo_evento": con({ ultimo_evento: undefined }),
    "respuesta null": () => json(null),
    "respuesta que es un objeto": () => json({ operaciones: [valida] }),
    "elemento null": () => json([null]),
    "elemento de texto": () => json(["OP-0001"]),
    "id numérico": con({ id: 1 }),
    "estado null": con({ estado: null }),
    "momento numérico": con({ momento: 1767615300000 }),
    "momento dentro de una lista": con({ momento: [valida.momento] }),
    "momento que no es una fecha": con({ momento: "1" }),
    "momento sin hora": con({ momento: "2026-01-05" }),
    "momento sin zona": con({ momento: "2026-01-05T09:15:00" }),
    "momento con texto de más": con({ momento: "2026-01-05T09:15:00-03:00 (ART)" }),
    "momento con el año extendido": con({ momento: "+002026-01-05T09:15:00-03:00" }),
    "momento en el mes 13": con({ momento: "2026-13-05T09:15:00-03:00" }),
    "ultimo_evento numérico": con({ ultimo_evento: 1 }),
    "codigos_motivo null": con({ codigos_motivo: null }),
    "codigos_motivo de texto": con({ codigos_motivo: "AM04" }),
    "un código que no es texto": con({ codigos_motivo: ["AM04", null] }),
    "una sola operación inválida entre válidas": () =>
      json([...RESUMENES, { ...valida, id: "OP-0006", codigos_motivo: undefined }]),
    "cuerpo que no es JSON": () => new Response("<!doctype html>", { status: 200 }),
  };

  for (const [caso, respuesta] of Object.entries(casos)) {
    cleanup(); // Cada caso empieza con la pantalla recién abierta.
    reemplazar("/api/operaciones", respuesta);
    render(<App />);

    await esperarErrorDeLaLista(caso);
  }

  // La búsqueda sigue disponible.
  buscar("OP-0001");
  await verOperacion("OP-0001");
  expect(eventosDelTrace()).toHaveLength(2);
});

test("test_valores_desconocidos_no_son_un_error", async () => {
  const desconocida = {
    ...resumen("OP-0001", "en revisión", "2026-01-05T12:00:00Z", "consulta al proveedor", [
      "ZZ99",
    ]),
    canal: "móvil",
  };
  const operaciones = [
    desconocida,
    resumen("OP-0002", "OK", "2026-01-05T11:00:00+00:00", "orden enviada"),
    resumen("OP-0003", "OK", "2026-01-05T07:00:00.123456-03:00", "orden enviada"),
    resumen("OP-0004", "OK", null, "orden enviada"),
  ];
  reemplazar("/api/operaciones", () => json(operaciones));
  render(<App />);
  await verLista();

  expect(filas()).toEqual([
    ["OP-0001", "Inicio 05/01/2026 12:00", "consulta al proveedor", "ZZ99", "en revisión"],
    ["OP-0002", "Inicio 05/01/2026 11:00", "orden enviada", "Sin código", "OK"],
    ["OP-0003", "Inicio 05/01/2026 07:00", "orden enviada", "Sin código", "OK"],
    ["OP-0004", "Sin eventos", "orden enviada", "Sin código", "OK"],
  ]);
  expect(screen.queryByRole("alert")).toBeNull();
  elegirOpcion("Estado", "en revisión");
  elegirOpcion("Código de motivo", "ZZ99");
  expect(idsDeLaLista()).toEqual(["OP-0001"]);

  // Con los mismos valores, lo que se rechaza es el formato.
  cleanup();
  reemplazar("/api/operaciones", () => json([{ ...desconocida, codigos_motivo: undefined }]));
  render(<App />);
  await esperarErrorDeLaLista("sin codigos_motivo");
});

test("test_error_en_diagnostico_conserva_el_trace", async () => {
  reemplazar("/api/diagnostico", sinConexion);
  render(<App />);
  await diagnosticar("OP-0001");

  expect((await screen.findByRole("alert")).textContent).toBe(ERROR_GENERICO);
  expect(eventosDelTrace()).toHaveLength(2);
  esperarSinDiagnostico();

  api.mockImplementation(async (url) => responder(url));
  pedirDiagnostico();
  await verCausa();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("test_carga_anunciada_con_boton_desactivado", async () => {
  const soltarConsulta = demorar("/api/operacion?id=OP-0001");
  const soltarDiagnostico = demorar("/api/diagnostico?id=OP-0001");
  render(<App />);

  buscar("OP-0001");
  const avance = screen.getByText("Consultando la operación…");
  expect(avance.role).toBe("status");
  const botonBuscar = screen.getByRole("button", { name: "Buscar" });
  expect(botonBuscar.getAttribute("aria-disabled")).toBe("true");
  fireEvent.click(botonBuscar);
  soltarConsulta();
  await verOperacion("OP-0001");
  expect(botonBuscar.getAttribute("aria-disabled")).toBe("false");
  // El foco pasa al título, así que el anuncio queda vacío para no repetirlo.
  expect(avance.isConnected).toBe(true);
  expect(avance.textContent).toBe("");

  const botonDiagnostico = screen.getByRole("button", { name: "Pedir diagnóstico" });
  const bloque = screen.getByRole("region", { name: "Diagnóstico" });
  const espera = within(bloque).getByRole("status");
  expect(espera.textContent).toBe("");
  expect(botonDiagnostico.getAttribute("aria-disabled")).toBe("false");
  pedirDiagnostico();
  expect(espera.textContent).toBe("Pidiendo el diagnóstico…");
  expect(botonDiagnostico.getAttribute("aria-disabled")).toBe("true");
  esperarSinDiagnostico();
  fireEvent.click(botonDiagnostico);
  soltarDiagnostico();
  await verCausa();
  expect(screen.queryByRole("button", { name: "Pedir diagnóstico" })).toBeNull();

  // Los clics durante la carga no repiten el pedido.
  const pedidos = api.mock.calls.filter(([url]) => url.endsWith("id=OP-0001"));
  expect(pedidos).toHaveLength(2);
});

test("test_descarta_respuesta_vieja", async () => {
  const soltarConsulta = demorar("/api/operacion?id=OP-0001");
  const soltarDiagnostico = demorar("/api/diagnostico?id=OP-0003");
  render(<App />);

  await elegir("OP-0001");
  await elegir("OP-0002");
  await verOperacion("OP-0002");
  soltarConsulta();
  await new Promise((resolver) => setTimeout(resolver, 20));
  await verOperacion("OP-0002");
  expect(screen.queryByRole("heading", { name: "Operación OP-0001" })).toBeNull();

  // Tampoco vale el diagnóstico pedido antes de cambiar de operación.
  await diagnosticar("OP-0003");
  await elegir("OP-0002");
  await verOperacion("OP-0002");
  soltarDiagnostico();
  await new Promise((resolver) => setTimeout(resolver, 20));
  esperarSinDiagnostico();

  // Ni una falla vieja.
  const soltarFalla = demorar("/api/operacion?id=OP-9999");
  buscar("OP-9999");
  await elegir("OP-0004");
  await verOperacion("OP-0004");
  soltarFalla();
  await new Promise((resolver) => setTimeout(resolver, 20));
  await verOperacion("OP-0004");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("test_recorrido_por_emisor", async () => {
  render(<App />);
  const carriles = () =>
    within(screen.getByRole("list", { name: "Emisores" }))
      .getAllByRole("listitem")
      .map((carril) => Array.from(carril.children, (parte) => parte.textContent));
  const demoras = () =>
    eventosDelTrace().map(
      (evento) => within(evento).queryByText(/^\+\d+ s$/)?.textContent ?? null,
    );
  const posiciones = () =>
    eventosDelTrace().map((evento) => evento.style.getPropertyValue("--a"));

  await elegir("OP-0005");
  await verOperacion("OP-0005");
  expect(screen.getByRole("heading", { name: "Recorrido por emisor" })).toBeTruthy();
  expect(carriles()).toEqual([
    ["origen", "3 eventos"],
    ["proveedor", "Sin eventos"],
    ["banco destino", "1 evento"],
  ]);
  expect(demoras()).toEqual([null, "+1 s", "+3 s", "+5 s"]);
  expect(posiciones()).toEqual(["0", "0", "2", "0"]);

  await elegir("OP-0002");
  await verOperacion("OP-0002");
  expect(carriles()).toEqual([
    ["origen", "2 eventos"],
    ["proveedor", "1 evento"],
    ["banco destino", "1 evento"],
  ]);
  expect(demoras()).toEqual([null, "+1 s", "+2 s", "+3 s"]);
  expect(posiciones()).toEqual(["0", "0", "1", "2"]);

  // A esta hora, convertida a UTC, la fecha sería la del día siguiente.
  const unEvento = operacion("OP-0001", "fallida", [
    ["EV-0101", "23:30:00", "orden enviada", "origen"],
  ]);
  reemplazar("/api/operacion?", () => json(unEvento));
  await elegir("OP-0001");
  await verOperacion("OP-0001");
  expect(ficha()).toBe("5 de enero de 2026 · 1 evento");
  expect(demoras()).toEqual([null]);
});

test("test_enlaces_a_la_evidencia", async () => {
  const conEvidencia = {
    diagnostico: {
      causa: "cuenta incorrecta",
      eventos_citados: ["EV-0502", "EV-0503"],
      recomendacion: "Pedir los datos correctos",
      evidencia_recomendacion: ["EV-0504"],
    },
    aviso: null,
  };
  reemplazar("/api/diagnostico", () => json(conEvidencia));
  render(<App />);
  await diagnosticar("OP-0005");
  await verCausa();

  const enlaces = screen.getAllByRole<HTMLAnchorElement>("link");
  expect(enlaces.map((e) => e.textContent)).toEqual(["EV-0502", "EV-0503", "EV-0504"]);
  for (const enlace of enlaces) {
    const id = enlace.textContent ?? "";
    expect(enlace.getAttribute("href")).toBe(`#${id}`);
    const destino = eventosDelTrace().filter((evento) => evento.id === id);
    expect(destino).toHaveLength(1);
    expect(within(destino[0]!).getByText(id)).toBeTruthy();
  }
});

test("test_volver_a_operaciones", async () => {
  const soltarDiagnostico = demorar("/api/diagnostico?id=OP-0001");
  render(<App />);
  await screen.findByRole("table", { name: "Operaciones" });
  const pantalla = screen.getByRole("main");
  expect(pantalla.classList.contains("sin-caso")).toBe(true);

  await diagnosticar("OP-0001");
  expect(pantalla.classList.contains("con-caso")).toBe(true);
  fireEvent.click(screen.getByRole("button", { name: "Volver a operaciones" }));

  const esperarLista = () => {
    expect(pantalla.classList.contains("sin-caso")).toBe(true);
    expect(screen.getByRole("table", { name: "Operaciones" })).toBeTruthy();
    expect(screen.queryByRole("button", { current: true })).toBeNull();
    expect(screen.queryByRole("button", { name: "Volver a operaciones" })).toBeNull();
    esperarSinOperacion();
    esperarSinDiagnostico();
  };
  esperarLista();

  // La respuesta que llega tarde no reabre la operación.
  soltarDiagnostico();
  await new Promise((resolver) => setTimeout(resolver, 20));
  esperarLista();

  await elegir("OP-0001");
  await verOperacion("OP-0001");
  esperarSinDiagnostico();
  expect(screen.getByRole("button", { name: "Pedir diagnóstico" })).toBeTruthy();
});

test("test_foco_en_cada_paso", async () => {
  render(<App />);
  const esperarFoco = (nombre: string) =>
    waitFor(() =>
      expect(document.activeElement).toBe(screen.getByRole("heading", { name: nombre })),
    );

  await elegir("OP-0001");
  await esperarFoco("Operación OP-0001");
  pedirDiagnostico();
  await esperarFoco("Causa: fondos insuficientes");

  buscar("OP-0005");
  await esperarFoco("Operación OP-0005");
  pedirDiagnostico();
  await esperarFoco("Caso no cubierto:");

  fireEvent.click(screen.getByRole("button", { name: "Volver a operaciones" }));
  await esperarFoco("Operaciones");
});

test("test_estado_pendiente_no_parece_falla", async () => {
  // "en revisión" no existe hoy: un estado nuevo tampoco debe parecer una falla.
  const operaciones = [
    operacion("OP-0001", "fallida", []),
    operacion("OP-0002", "pendiente", []),
    operacion("OP-0003", "en revisión", []),
  ];
  api.mockImplementation(async (url) =>
    json(
      url === "/api/operaciones"
        ? operaciones.map(({ id, estado }) => resumen(id, estado, null, null))
        : operaciones.find(({ id }) => url.endsWith(id)),
    ),
  );
  render(<App />);
  const tabla = await verLista();
  const detalle = screen.getByRole("region", { name: "Detalle" });

  const apariencia = (texto: string) =>
    [tabla, detalle].map((zona) => {
      const etiqueta = within(zona).getByText(texto).closest(".estado");
      return {
        icono: etiqueta?.querySelector("svg") != null,
        falla: etiqueta?.classList.contains("estado-fallida"),
      };
    });

  for (const { id, estado } of operaciones) {
    await elegir(id);
    await verOperacion(id);
    const esFallida = estado === "fallida";
    const esperada = { icono: esFallida, falla: esFallida };
    // En la lista y en la operación abierta.
    expect(apariencia(estado)).toEqual([esperada, esperada]);
  }
});
