import json
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from app.dominio import (
    FORMATO_ID,
    CodigoMotivo,
    Emisor,
    EstadoOperacion,
    Evento,
    Operacion,
    TipoEvento,
)

RUTA_OPERACIONES = Path(__file__).parent / "datos" / "operaciones.json"


class DatosInvalidosError(Exception):
    pass


def cargar_operaciones(ruta: Path) -> dict[str, Operacion]:
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DatosInvalidosError(f"No se pudo leer {ruta}: {error}") from error
    if not isinstance(datos, list):
        raise DatosInvalidosError(f"{ruta}: se esperaba una lista de operaciones")

    operaciones: dict[str, Operacion] = {}
    for posicion, dato in enumerate(datos, start=1):
        try:
            operacion = _leer_operacion(dato)
            if operacion.id in operaciones:
                raise DatosInvalidosError("ID de operación duplicado")
        except DatosInvalidosError as error:
            lugar = _ubicar(dato, posicion)
            raise DatosInvalidosError(f"{ruta}, {lugar}: {error}") from error
        operaciones[operacion.id] = operacion

    return dict(sorted(operaciones.items()))


def _ubicar(dato: Any, posicion: int) -> str:
    id_operacion = dato.get("id") if isinstance(dato, dict) else None
    if _es_id_de_operacion(id_operacion):
        return f"operación {id_operacion}"
    return f"operación en la posición {posicion}"


def _es_id_de_operacion(valor: Any) -> bool:
    return isinstance(valor, str) and FORMATO_ID.fullmatch(valor) is not None


def _leer_operacion(dato: Any) -> Operacion:
    id_operacion = _campo(dato, "id")
    if not _es_id_de_operacion(id_operacion):
        raise _valor_invalido("id", id_operacion)
    estado = _opcion(EstadoOperacion, "estado", _campo(dato, "estado"))
    trace = _campo(dato, "trace")
    if not isinstance(trace, list):
        raise _valor_invalido("trace", trace)

    eventos: dict[str, Evento] = {}
    for dato_evento in trace:
        evento = _leer_evento(dato_evento)
        if evento.id in eventos:
            raise DatosInvalidosError(f"ID de evento duplicado: {evento.id}")
        eventos[evento.id] = evento

    # sorted es estable: ante el mismo momento queda el orden del archivo.
    ordenados = sorted(eventos.values(), key=lambda e: e.momento)
    return Operacion(id_operacion, estado, tuple(ordenados))


def _leer_evento(dato: Any) -> Evento:
    id_evento = _campo(dato, "id")
    if not isinstance(id_evento, str) or not id_evento:
        raise _valor_invalido("id", id_evento)
    codigo = dato.get("codigo_motivo")
    return Evento(
        id=id_evento,
        tipo=_opcion(TipoEvento, "tipo", _campo(dato, "tipo")),
        codigo_motivo=(
            None if codigo is None else _opcion(CodigoMotivo, "codigo_motivo", codigo)
        ),
        momento=_leer_momento(_campo(dato, "momento")),
        emisor=_opcion(Emisor, "emisor", _campo(dato, "emisor")),
    )


def _leer_momento(valor: Any) -> datetime:
    try:
        momento = datetime.fromisoformat(valor)
    except (TypeError, ValueError) as error:
        raise _valor_invalido("momento", valor) from error
    if momento.tzinfo is None:
        raise DatosInvalidosError(f"'momento' sin zona horaria: {valor!r}")
    return momento


def _campo(dato: Any, nombre: str) -> Any:
    if not isinstance(dato, dict):
        raise DatosInvalidosError(f"se esperaba un objeto: {dato!r}")
    if nombre not in dato:
        raise DatosInvalidosError(f"falta el campo '{nombre}'")
    return dato[nombre]


def _opcion[E: StrEnum](opciones: type[E], nombre: str, valor: Any) -> E:
    try:
        return opciones(valor)
    except ValueError as error:
        raise _valor_invalido(nombre, valor) from error


def _valor_invalido(nombre: str, valor: Any) -> DatosInvalidosError:
    return DatosInvalidosError(f"valor inválido en '{nombre}': {valor!r}")
