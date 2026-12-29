import { type Ref, useEffect, useRef } from "react";
import {
  type Diagnostico as DatosDiagnostico,
  ERROR_GENERICO,
  type Pedido,
  type ResultadoDiagnostico,
} from "../api";

interface Props {
  pedido: Pedido<ResultadoDiagnostico>;
  onPedir: () => void;
}

export function Diagnostico({ pedido, onPedir }: Props) {
  const titulo = useRef<HTMLHeadingElement>(null);
  const cargando = pedido?.fase === "cargando";
  const resultado = pedido?.fase === "listo" ? pedido.datos : null;

  // El botón, que tenía el foco, desaparece al llegar el resultado.
  useEffect(() => {
    if (resultado) titulo.current?.focus({ preventScroll: true });
  }, [resultado]);

  return (
    <section className="diagnostico" aria-label="Diagnóstico">
      {resultado?.aviso && <Aviso texto={resultado.aviso} titulo={titulo} />}
      {resultado?.diagnostico && (
        <Conclusion diagnostico={resultado.diagnostico} titulo={titulo} />
      )}
      {!resultado && (
        <>
          <h3>Diagnóstico</h3>
          <div className="accion">
            {/* aria-disabled, y no disabled, para no perder el foco del teclado. */}
            <button
              type="button"
              className="pedir"
              aria-disabled={cargando}
              onClick={() => {
                if (!cargando) onPedir();
              }}
            >
              Pedir diagnóstico
            </button>
            {pedido?.fase === "error" && (
              <p role="alert" className="error">
                {ERROR_GENERICO}
              </p>
            )}
            {/* Siempre presente, para que los lectores de pantalla anuncien el cambio. */}
            <p role="status" className="pidiendo">
              {cargando && "Pidiendo el diagnóstico…"}
            </p>
          </div>
        </>
      )}
    </section>
  );
}

interface PropsAviso {
  texto: string;
  titulo: Ref<HTMLHeadingElement>;
}

/** Si el texto tiene ": ", se ve como título y párrafo. El separador queda para el lector. */
function Aviso({ texto, titulo }: PropsAviso) {
  const corte = texto.indexOf(": ");
  if (corte === -1) {
    return (
      <h3 ref={titulo} tabIndex={-1}>
        {texto}
      </h3>
    );
  }
  return (
    <>
      <h3 ref={titulo} tabIndex={-1}>
        {texto.slice(0, corte)}
        <span className="solo-lector">: </span>
      </h3>
      <p className="explicacion">{texto.slice(corte + 2)}</p>
    </>
  );
}

interface PropsConclusion {
  diagnostico: DatosDiagnostico;
  titulo: Ref<HTMLHeadingElement>;
}

function Conclusion({ diagnostico, titulo }: PropsConclusion) {
  return (
    <div className="conclusion">
      <h3 ref={titulo} tabIndex={-1}>
        Causa: <span className="causa">{diagnostico.causa}</span>
      </h3>
      <dl>
        <div>
          <dt>Recomendación</dt>
          <dd className="recomendacion">{diagnostico.recomendacion}</dd>
        </div>
        <div>
          <dt>Eventos citados</dt>
          <dd>
            <Evidencia ids={diagnostico.eventos_citados} />
          </dd>
        </div>
        <div>
          <dt>Evidencia de la recomendación</dt>
          <dd>
            <Evidencia ids={diagnostico.evidencia_recomendacion} />
          </dd>
        </div>
      </dl>
    </div>
  );
}

/** Enlaces a los eventos del trace. */
function Evidencia({ ids }: { ids: string[] }) {
  if (ids.length === 0) return "Sin eventos";
  return (
    <ul role="list" className="evidencia">
      {ids.map((id) => (
        <li key={id}>
          <a href={`#${id}`}>{id}</a>
        </li>
      ))}
    </ul>
  );
}
