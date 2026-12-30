import { type ReactNode, type RefObject, useId, useState } from "react";
import { ERROR_GENERICO, type Pedido, type ResumenOperacion } from "../api";
import { type Filtros, opcionesDe, type Orden, prepararBandeja } from "../bandeja";

interface Props {
  lista: Pedido<ResumenOperacion[]>;
  idConsultado: string | null;
  titulo: RefObject<HTMLHeadingElement | null>;
  onElegir: (id: string) => void;
}

const SIN_FILTROS: Filtros = { estado: "", codigo: "" };

export function ListaOperaciones({ lista, idConsultado, titulo, onElegir }: Props) {
  const [filtros, setFiltros] = useState(SIN_FILTROS);
  const [orden, setOrden] = useState<Orden>("recientes");

  const cargada = lista?.fase === "listo";
  const operaciones = cargada ? lista.datos : [];
  const { estados, codigos } = opcionesDe(operaciones);
  const visibles = prepararBandeja(operaciones, filtros, orden);

  function quitarFiltros() {
    setFiltros(SIN_FILTROS);
    // El botón desaparece: sin esto, el foco del teclado se perdería.
    titulo.current?.focus();
  }

  return (
    <div className="lista">
      <h2 id="titulo-lista" ref={titulo} tabIndex={-1}>
        Operaciones
      </h2>
      {cargada && (
        <div className="filtros">
          <Selector
            etiqueta="Estado"
            valor={filtros.estado}
            onCambiar={(estado) => setFiltros({ ...filtros, estado })}
          >
            <option value="">Todos</option>
            {estados.map((estado) => (
              <option key={estado}>{estado}</option>
            ))}
          </Selector>
          <Selector
            etiqueta="Código de motivo"
            valor={filtros.codigo}
            onCambiar={(codigo) => setFiltros({ ...filtros, codigo })}
          >
            <option value="">Todos</option>
            {codigos.map((codigo) => (
              <option key={codigo}>{codigo}</option>
            ))}
          </Selector>
          <Selector
            etiqueta="Ordenar por"
            valor={orden}
            onCambiar={(elegido) => setOrden(elegido as Orden)}
          >
            <option value="recientes">Inicio más reciente primero</option>
            <option value="antiguas">Inicio más antiguo primero</option>
            <option value="id">ID</option>
          </Selector>
        </div>
      )}
      {lista?.fase === "error" ? (
        <p role="alert" className="error">
          {ERROR_GENERICO}. Recargá la página para volver a cargar la lista
        </p>
      ) : (
        // Siempre presente, para que los lectores de pantalla anuncien el cambio.
        <p role="status" className="secundario">
          {cargada
            ? textoDelConteo(visibles.length, operaciones.length)
            : "Cargando las operaciones…"}
        </p>
      )}
      {operaciones.length > 0 && visibles.length === 0 && (
        <button type="button" className="quitar-filtros" onClick={quitarFiltros}>
          Quitar filtros
        </button>
      )}
      {visibles.length > 0 && (
        <table aria-labelledby="titulo-lista">
          <thead>
            <tr>
              <th scope="col">Operación</th>
              <th scope="col">Último evento</th>
              <th scope="col">Códigos en el recorrido</th>
              <th scope="col">Estado</th>
            </tr>
          </thead>
          <tbody>
            {visibles.map(({ id, estado, momento, ultimo_evento, codigos_motivo }) => (
              <tr key={id}>
                <th scope="row">
                  <button
                    type="button"
                    aria-current={id === idConsultado}
                    onClick={() => onElegir(id)}
                  >
                    {id}
                  </button>
                  {momento === null ? (
                    <span className="secundario">Sin eventos</span>
                  ) : (
                    <span className="secundario">
                      Inicio <time dateTime={momento}>{fechaYHora(momento)}</time>
                    </span>
                  )}
                </th>
                <td data-rotulo="Último evento">{ultimo_evento ?? "Sin eventos"}</td>
                <td
                  data-rotulo="Códigos en el recorrido"
                  className={codigos_motivo.length > 0 ? "mono" : "secundario"}
                >
                  {codigos_motivo.join(", ") || "Sin código"}
                </td>
                <td>
                  <EtiquetaEstado estado={estado} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

interface PropsSelector {
  etiqueta: string;
  valor: string;
  onCambiar: (valor: string) => void;
  children: ReactNode;
}

function Selector({ etiqueta, valor, onCambiar, children }: PropsSelector) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id}>{etiqueta}</label>
      <select id={id} value={valor} onChange={(evento) => onCambiar(evento.target.value)}>
        {children}
      </select>
    </div>
  );
}

function textoDelConteo(visibles: number, total: number): string {
  if (total > 0 && visibles === 0) return "Ninguna operación coincide con los filtros";
  return `Mostrando ${visibles} de ${total} operaciones`;
}

/** Recorta el texto ISO para no convertir la hora a la zona del navegador. */
function fechaYHora(momento: string): string {
  const [anio, mes, dia] = momento.slice(0, 10).split("-");
  return `${dia}/${mes}/${anio} ${momento.slice(11, 16)}`;
}

/** Los demás estados van en color neutro y sin ícono, para que no parezcan una falla. */
const APARIENCIAS: Record<string, { clase: string; icono: string }> = {
  fallida: { clase: "estado-fallida", icono: "M4 4l8 8M12 4l-8 8" },
  OK: { clase: "estado-ok", icono: "M3 8.5l3.5 3.5L13 4.5" },
};

export function EtiquetaEstado({ estado }: { estado: string }) {
  const apariencia = APARIENCIAS[estado];
  return (
    <span className={`estado ${apariencia?.clase ?? ""}`}>
      {apariencia && (
        <svg viewBox="0 0 16 16" aria-hidden="true">
          <path d={apariencia.icono} />
        </svg>
      )}
      <span>{estado}</span>
    </span>
  );
}
