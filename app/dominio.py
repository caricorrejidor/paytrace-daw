from dataclasses import dataclass
from enum import StrEnum


class EstadoOperacion(StrEnum):
    OK = "OK"
    FALLIDA = "fallida"
    PENDIENTE = "pendiente"


class CodigoMotivo(StrEnum):
    AM04 = "AM04"
    AC01 = "AC01"
    AB05 = "AB05"


class TipoEvento(StrEnum):
    ORDEN_ENVIADA = "orden enviada"
    DEBITO_ORIGEN = "débito en origen"
    RECHAZO_ORIGEN = "rechazo en origen"
    RECHAZO_DESTINO = "rechazo del banco destino"
    RECHAZO_TIMEOUT = "rechazo por timeout"
    REVERSA_DEBITO = "reversa del débito"
    ACREDITACION_DESTINO = "acreditación en destino"


@dataclass(frozen=True)
class Evento:
    id: str
    tipo: TipoEvento
    codigo_motivo: CodigoMotivo | None = None


@dataclass(frozen=True)
class Operacion:
    id: str
    estado: EstadoOperacion
    trace: tuple[Evento, ...]


@dataclass(frozen=True)
class Diagnostico:
    causa: str
    eventos_citados: tuple[str, ...]
    recomendacion: str
    evidencia_recomendacion: tuple[str, ...]
