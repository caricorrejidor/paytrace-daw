import { useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import {
  consultarOperacion,
  ERROR_GENERICO,
  type Evento,
  IdRechazadoError,
  listarOperaciones,
  type Operacion,
  type Pedido,
  pedirDiagnostico,
  type ResultadoDiagnostico,
  type ResumenOperacion,
} from "./api";
import { Buscador } from "./componentes/Buscador";
import { Diagnostico } from "./componentes/Diagnostico";
import { EtiquetaEstado, ListaOperaciones } from "./componentes/ListaOperaciones";
import { contarEventos, segundosEntre, Trace } from "./componentes/Trace";

export function App() {
  const [lista, setLista] = useState<Pedido<ResumenOperacion[]>>({ fase: "cargando" });
  const [textoBuscado, setTextoBuscado] = useState("");
  const [idPedido, setIdPedido] = useState("");
  const [consulta, setConsulta] = useState<Pedido<Operacion>>(null);
  const [diagnostico, setDiagnostico] = useState<Pedido<ResultadoDiagnostico>>(null);
  const ultimoPedido = useRef(0);
  const tituloLista = useRef<HTMLHeadingElement>(null);
  const tituloOperacion = useRef<HTMLHeadingElement>(null);

  const operacion = consulta?.fase === "listo" ? consulta.datos : null;
  const resultado = diagnostico?.fase === "listo" ? diagnostico.datos : null;
  const falla = consulta?.fase === "error" ? consulta.error : null;
  const errorDeId = falla instanceof IdRechazadoError ? falla.message : null;

  useEffect(() => {
    listarOperaciones().then(
      (datos) => setLista({ fase: "listo", datos }),
      (error: unknown) => setLista({ fase: "error", error }),
    );
  }, []);

  useEffect(() => {
    if (operacion) tituloOperacion.current?.focus();
  }, [operacion]);

  /** Muestra el avance de un pedido, salvo que ya se haya hecho otro después. */
  async function seguir<T>(pedido: Promise<T>, mostrar: (estado: Pedido<T>) => void) {
    const numero = ++ultimoPedido.current;
    mostrar({ fase: "cargando" });
    const resultado = await pedido.then(
      (datos): Pedido<T> => ({ fase: "listo", datos }),
      (error: unknown): Pedido<T> => ({ fase: "error", error }),
    );
    if (numero === ultimoPedido.current) mostrar(resultado);
  }

  function consultar(id: string) {
    setIdPedido(id);
    setDiagnostico(null);
    void seguir(consultarOperacion(id), setConsulta);
  }

  function elegirDeLaLista(id: string) {
    setTextoBuscado("");
    consultar(id);
  }

  function volverALaLista() {
    ultimoPedido.current++; // Descarta la respuesta de un pedido en curso.
    // La lista tiene que estar a la vista para poder recibir el foco.
    flushSync(() => {
      setIdPedido("");
      setConsulta(null);
      setDiagnostico(null);
    });
    tituloLista.current?.focus();
  }

  return (
    <>
      <header className="barra">
        <h1>PayTrace</h1>
        <p className="secundario">Datos simulados: ninguna operación ni persona es real</p>
        <Buscador
          texto={textoBuscado}
          cargando={consulta?.fase === "cargando"}
          error={errorDeId}
          onCambiar={setTextoBuscado}
          onBuscar={consultar}
        />
      </header>
      <main className={claseDePantalla(consulta)}>
        <ListaOperaciones
          lista={lista}
          idConsultado={falla ? null : idPedido}
          titulo={tituloLista}
          onElegir={elegirDeLaLista}
        />
        <section className="caso" aria-label="Detalle">
          <p role="status" className="secundario">
            {textoDeEstado(consulta)}
          </p>
          {falla !== null && errorDeId === null && (
            <p role="alert" className="error">
              {ERROR_GENERICO}
            </p>
          )}
          {operacion && (
            <>
              <button type="button" className="volver" onClick={volverALaLista}>
                <svg viewBox="0 0 18 18" aria-hidden="true">
                  <path d="M11 4l-5 5 5 5" />
                </svg>
                Volver a operaciones
              </button>
              <div className="ficha">
                <h2 ref={tituloOperacion} tabIndex={-1}>
                  <span className="solo-lector">Operación</span> {operacion.id}
                </h2>
                <EtiquetaEstado estado={operacion.estado} />
                <Resumen eventos={operacion.trace} />
              </div>
              <Diagnostico
                pedido={diagnostico}
                onPedir={() => void seguir(pedirDiagnostico(operacion.id), setDiagnostico)}
              />
              <Trace
                eventos={operacion.trace}
                citados={resultado?.diagnostico?.eventos_citados ?? []}
              />
            </>
          )}
        </section>
      </main>
    </>
  );
}

/** Fecha, cantidad de eventos y segundos entre el primero y el último. */
function Resumen({ eventos }: { eventos: Evento[] }) {
  const primero = eventos[0];
  const ultimo = eventos.at(-1);
  if (!primero || !ultimo) return <p>{contarEventos(0)}</p>;

  const duracion = eventos.length > 1 ? ` en ${segundosEntre(primero, ultimo)} s` : "";
  return (
    <p>
      <time dateTime={primero.momento.slice(0, 10)}>{fechaEnPalabras(primero.momento)}</time>
      {` · ${contarEventos(eventos.length)}${duracion}`}
    </p>
  );
}

const MESES = [
  "enero",
  "febrero",
  "marzo",
  "abril",
  "mayo",
  "junio",
  "julio",
  "agosto",
  "septiembre",
  "octubre",
  "noviembre",
  "diciembre",
];

/** Recorta la fecha del texto ISO para no convertirla a la zona del navegador. */
function fechaEnPalabras(momento: string): string {
  const [anio, mes, dia] = momento.slice(0, 10).split("-").map(Number);
  return `${dia} de ${MESES[Number(mes) - 1]} de ${anio}`;
}

/** En pantallas angostas, el CSS muestra solo la lista o solo la operación. */
function claseDePantalla(consulta: Pedido<Operacion>): string {
  if (consulta === null) return "mesa sin-caso";
  // Durante la carga o con un error, la lista sigue a la vista.
  return consulta.fase === "listo" ? "mesa con-caso" : "mesa";
}

function textoDeEstado(consulta: Pedido<Operacion>): string {
  if (consulta === null) return "Elegí una operación de la lista o buscala por su ID";
  return consulta.fase === "cargando" ? "Consultando la operación…" : "";
}
