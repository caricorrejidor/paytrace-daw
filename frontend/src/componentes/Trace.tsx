import type { CSSProperties } from "react";
import type { Evento } from "../api";

interface Props {
  eventos: Evento[];
  citados: string[];
}

const EMISORES = ["origen", "proveedor", "banco destino"];

export function Trace({ eventos, citados }: Props) {
  return (
    <section className="recorrido">
      <h3 id="titulo-recorrido">Recorrido por emisor</h3>
      <div className="plano">
        {/* Safari deja de anunciar una lista sin marcadores, salvo con role. */}
        <ul role="list" className="carriles" aria-label="Emisores">
          {EMISORES.map((emisor) => {
            const cantidad = eventos.filter((evento) => evento.emisor === emisor).length;
            return (
              <li key={emisor} className={cantidad === 0 ? "sin-eventos" : undefined}>
                <strong>{emisor}</strong>
                <span>{contarEventos(cantidad)}</span>
              </li>
            );
          })}
        </ul>
        <ol role="list" className="eventos" aria-labelledby="titulo-recorrido">
          {eventos.map((evento, i) => (
            <EventoDelTrace
              key={evento.id}
              evento={evento}
              anterior={eventos[i - 1]}
              citado={citados.includes(evento.id)}
            />
          ))}
        </ol>
      </div>
    </section>
  );
}

interface PropsEvento {
  evento: Evento;
  anterior: Evento | undefined;
  citado: boolean;
}

function EventoDelTrace({ evento, anterior, citado }: PropsEvento) {
  const { sentido, estilo } = ubicar(evento, anterior);

  return (
    <li id={evento.id} className="evento" style={estilo}>
      <div className="reloj">
        {anterior && <span className="demora">+{segundosEntre(anterior, evento)} s</span>}
        {/* Se recorta del texto para no convertirla a la zona del navegador. */}
        <time dateTime={evento.momento}>{evento.momento.slice(11, 19)}</time>
      </div>
      <div className="pista">
        {anterior && (
          <div className={`tramo ${sentido}`} aria-hidden="true">
            <i className="baja" />
            <i className="llega" />
          </div>
        )}
        <div className="hecho">
          <Nodo tipo={evento.tipo} />
          <h4>
            {citado ? (
              <>
                <mark>{evento.tipo}</mark>
                <span className="solo-lector"> (evento citado)</span>
              </>
            ) : (
              evento.tipo
            )}
          </h4>
          <p className="solo-lector emisor">
            Emisor: <span>{evento.emisor}</span>
          </p>
          <p>
            <span className="mono">{evento.id}</span>
            {evento.codigo_motivo && (
              <>
                {" · "}
                <span className="codigo">
                  Código <strong className="mono">{evento.codigo_motivo}</strong>
                </span>
              </>
            )}
          </p>
        </div>
      </div>
    </li>
  );
}

function Nodo({ tipo }: { tipo: string }) {
  if (tipo.startsWith("rechazo")) {
    return (
      <svg className="nodo nodo-rechazo" viewBox="0 0 28 28" aria-hidden="true">
        <circle cx="14" cy="14" r="12" />
        <path d="M10 10l8 8M18 10l-8 8" />
      </svg>
    );
  }
  if (tipo.startsWith("reversa")) {
    return (
      <svg className="nodo" viewBox="0 0 28 28" aria-hidden="true">
        <circle cx="14" cy="14" r="12" />
        <path d="M12 9l-4 4 4 4M8.5 13H17a3 3 0 0 1 0 6h-2" />
      </svg>
    );
  }
  return (
    <svg className="nodo" viewBox="0 0 28 28" aria-hidden="true">
      <circle cx="14" cy="14" r="6" fill="currentColor" />
    </svg>
  );
}

/** Carril del evento y tramo que lo une con el anterior, como variables para el CSS. */
function ubicar(evento: Evento, anterior: Evento | undefined) {
  const carril = EMISORES.indexOf(evento.emisor);
  const desde = anterior ? EMISORES.indexOf(anterior.emisor) : carril;
  // Una ayuda visual, no una escala exacta: después de 20 s deja de crecer.
  const alto = anterior ? 24 + Math.min(segundosEntre(anterior, evento), 20) * 8 : 0;
  return {
    sentido: carril === desde ? "recto" : carril > desde ? "derecha" : "izquierda",
    estilo: {
      "--a": carril,
      "--min": Math.min(carril, desde),
      "--ancho": Math.abs(carril - desde),
      "--alto": `${alto}px`,
    } as CSSProperties,
  };
}

export function segundosEntre(anterior: Evento, actual: Evento): number {
  return Math.round((Date.parse(actual.momento) - Date.parse(anterior.momento)) / 1000);
}

export function contarEventos(cantidad: number): string {
  if (cantidad === 0) return "Sin eventos";
  return cantidad === 1 ? "1 evento" : `${cantidad} eventos`;
}
