import type { Ref } from "react";
import { ERROR_GENERICO, type Pedido, type ResumenOperacion } from "../api";

interface Props {
  lista: Pedido<ResumenOperacion[]>;
  idConsultado: string | null;
  titulo: Ref<HTMLHeadingElement>;
  onElegir: (id: string) => void;
}

export function ListaOperaciones({ lista, idConsultado, titulo, onElegir }: Props) {
  const cargada = lista?.fase === "listo";

  return (
    <div className="lista">
      <h2 id="titulo-lista" ref={titulo} tabIndex={-1}>
        Operaciones
      </h2>
      {lista?.fase === "error" ? (
        <p role="alert" className="error">
          {ERROR_GENERICO}. Recargá la página para volver a cargar la lista
        </p>
      ) : (
        // Siempre presente, para que los lectores de pantalla anuncien el cambio.
        <p role="status" className={cargada ? "solo-lector" : "secundario"}>
          {cargada ? "Operaciones cargadas" : "Cargando las operaciones…"}
        </p>
      )}
      {cargada && (
        <table aria-labelledby="titulo-lista">
          <thead>
            <tr>
              <th scope="col">
                <span className="solo-lector">ID</span>
              </th>
              <th scope="col">
                <span className="solo-lector">Estado</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {lista.datos.map(({ id, estado }) => (
              <tr key={id}>
                <th scope="row">
                  <button
                    type="button"
                    aria-current={id === idConsultado}
                    onClick={() => onElegir(id)}
                  >
                    {id}
                  </button>
                </th>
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
