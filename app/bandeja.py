from dataclasses import dataclass
from datetime import datetime

from app.dominio import CodigoMotivo, EstadoOperacion, Operacion, TipoEvento


@dataclass(frozen=True)
class ResumenOperacion:
    id: str
    estado: EstadoOperacion
    momento: datetime | None = None
    ultimo_evento: TipoEvento | None = None
    codigos_motivo: tuple[CodigoMotivo, ...] = ()


def resumir(operacion: Operacion) -> ResumenOperacion:
    trace = operacion.trace
    if not trace:
        return ResumenOperacion(operacion.id, operacion.estado)

    codigos = [e.codigo_motivo for e in trace if e.codigo_motivo is not None]
    return ResumenOperacion(
        id=operacion.id,
        estado=operacion.estado,
        momento=trace[0].momento,
        ultimo_evento=trace[-1].tipo,
        # dict.fromkeys quita los repetidos y conserva el orden del trace.
        codigos_motivo=tuple(dict.fromkeys(codigos)),
    )
