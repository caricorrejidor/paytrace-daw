import re
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

# Usar con fullmatch. [0-9] y no \d, que también acepta dígitos no ASCII.
FORMATO_ID = re.compile(r"OP-[0-9]{4}")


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
    ACEPTACION_PROVEEDOR = "aceptación del proveedor"
    RECHAZO_ORIGEN = "rechazo en origen"
    RECHAZO_DESTINO = "rechazo del banco destino"
    RECHAZO_TIMEOUT = "rechazo por timeout"
    REVERSA_DEBITO = "reversa del débito"
    ACREDITACION_DESTINO = "acreditación en destino"


class Emisor(StrEnum):
    ORIGEN = "origen"
    PROVEEDOR = "proveedor"
    BANCO_DESTINO = "banco destino"


@dataclass(frozen=True)
class Evento:
    id: str
    tipo: TipoEvento
    codigo_motivo: CodigoMotivo | None = None
    momento: datetime | None = None
    emisor: Emisor | None = None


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
