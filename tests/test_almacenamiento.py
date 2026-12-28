import json
from copy import deepcopy
from pathlib import Path

import pytest

from app.almacenamiento import (
    RUTA_OPERACIONES,
    DatosInvalidosError,
    cargar_operaciones,
)
from app.dominio import CodigoMotivo, Emisor, EstadoOperacion, TipoEvento

# Tabla "Operaciones simuladas" del change FEAT-002.
OPERACIONES_ESPERADAS = {
    "OP-0001": (
        EstadoOperacion.FALLIDA,
        [
            (TipoEvento.ORDEN_ENVIADA, None),
            (TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04),
        ],
    ),
    "OP-0002": (
        EstadoOperacion.OK,
        [
            (TipoEvento.ORDEN_ENVIADA, None),
            (TipoEvento.DEBITO_ORIGEN, None),
            (TipoEvento.ACEPTACION_PROVEEDOR, None),
            (TipoEvento.ACREDITACION_DESTINO, None),
        ],
    ),
    "OP-0003": (
        EstadoOperacion.FALLIDA,
        [
            (TipoEvento.ORDEN_ENVIADA, None),
            (TipoEvento.DEBITO_ORIGEN, None),
            (TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04),
        ],
    ),
    "OP-0004": (
        EstadoOperacion.FALLIDA,
        [
            (TipoEvento.ORDEN_ENVIADA, None),
            (TipoEvento.DEBITO_ORIGEN, None),
            (TipoEvento.REVERSA_DEBITO, None),
        ],
    ),
    "OP-0005": (
        EstadoOperacion.FALLIDA,
        [
            (TipoEvento.ORDEN_ENVIADA, None),
            (TipoEvento.DEBITO_ORIGEN, None),
            (TipoEvento.RECHAZO_DESTINO, CodigoMotivo.AC01),
            (TipoEvento.REVERSA_DEBITO, None),
        ],
    ),
}

EMISOR_ESPERADO = {
    TipoEvento.ORDEN_ENVIADA: Emisor.ORIGEN,
    TipoEvento.DEBITO_ORIGEN: Emisor.ORIGEN,
    TipoEvento.REVERSA_DEBITO: Emisor.ORIGEN,
    TipoEvento.RECHAZO_ORIGEN: Emisor.ORIGEN,
    TipoEvento.ACEPTACION_PROVEEDOR: Emisor.PROVEEDOR,
    TipoEvento.RECHAZO_DESTINO: Emisor.BANCO_DESTINO,
    TipoEvento.ACREDITACION_DESTINO: Emisor.BANCO_DESTINO,
}

EVENTO = {
    "id": "EV-1",
    "momento": "2026-01-05T10:00:00-03:00",
    "tipo": "orden enviada",
    "emisor": "origen",
}
OPERACION = {"id": "OP-0101", "estado": "fallida", "trace": [EVENTO]}


def escribir(carpeta: Path, datos: object) -> Path:
    ruta = carpeta / "operaciones.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta


def test_carga_las_cinco_operaciones():
    operaciones = cargar_operaciones(RUTA_OPERACIONES)

    obtenidas = {
        id_operacion: (
            operacion.estado,
            [(e.tipo, e.codigo_motivo) for e in operacion.trace],
        )
        for id_operacion, operacion in operaciones.items()
    }
    assert obtenidas == OPERACIONES_ESPERADAS
    assert [o.id for o in operaciones.values()] == list(OPERACIONES_ESPERADAS)


def test_operaciones_ordenadas_por_id(tmp_path):
    datos = [OPERACION | {"id": i} for i in ("OP-0103", "OP-0101", "OP-0102")]

    operaciones = cargar_operaciones(escribir(tmp_path, datos))

    assert list(operaciones) == ["OP-0101", "OP-0102", "OP-0103"]


def test_trace_ordenado_por_momento(tmp_path):
    # EV-1 es el más antiguo aunque su hora local sea la mayor. EV-4 y EV-3
    # comparten el momento: queda primero el que está primero en el archivo.
    trace = [
        EVENTO | {"id": "EV-4", "momento": "2026-01-05T10:02:00-03:00"},
        EVENTO | {"id": "EV-3", "momento": "2026-01-05T10:02:00-03:00"},
        EVENTO | {"id": "EV-2", "momento": "2026-01-05T10:01:00-03:00"},
        EVENTO | {"id": "EV-1", "momento": "2026-01-05T13:00:00+00:00"},
    ]

    operaciones = cargar_operaciones(
        escribir(tmp_path, [OPERACION | {"trace": trace}])
    )

    ids = [e.id for e in operaciones["OP-0101"].trace]
    assert ids == ["EV-1", "EV-2", "EV-4", "EV-3"]


def test_eventos_con_hora_y_emisor():
    operaciones = cargar_operaciones(RUTA_OPERACIONES)
    eventos = [e for o in operaciones.values() for e in o.trace]

    assert len(eventos) == 16
    assert len({e.id for e in eventos}) == 16
    for evento in eventos:
        assert evento.momento is not None
        assert evento.momento.utcoffset() is not None
        assert evento.emisor == EMISOR_ESPERADO[evento.tipo]


@pytest.mark.parametrize(
    "contenido",
    [None, b"", b"[{", b"\xff\xfe", b"{}", b"null"],
    ids=["faltante", "vacio", "incompleto", "no_utf8", "objeto", "null"],
)
def test_archivo_faltante_o_mal_formado_rechazado(tmp_path, contenido):
    ruta = tmp_path / "operaciones.json"
    if contenido is not None:
        ruta.write_bytes(contenido)

    with pytest.raises(DatosInvalidosError) as error:
        cargar_operaciones(ruta)
    assert str(ruta) in str(error.value)


@pytest.mark.parametrize(
    ("campo", "lugar"),
    [("id", "posición 2"), ("estado", "OP-0102"), ("trace", "OP-0102")],
)
def test_campo_faltante_rechazado(tmp_path, campo, lugar):
    incompleta = OPERACION | {"id": "OP-0102"}
    del incompleta[campo]

    with pytest.raises(DatosInvalidosError) as error:
        cargar_operaciones(escribir(tmp_path, [OPERACION, incompleta]))
    assert lugar in str(error.value)
    assert f"falta el campo '{campo}'" in str(error.value)


@pytest.mark.parametrize("campo", ["id", "momento", "tipo", "emisor"])
def test_campo_faltante_en_evento_rechazado(tmp_path, campo):
    operacion = deepcopy(OPERACION)
    del operacion["trace"][0][campo]

    with pytest.raises(DatosInvalidosError) as error:
        cargar_operaciones(escribir(tmp_path, [operacion]))
    assert "OP-0101" in str(error.value)
    assert f"falta el campo '{campo}'" in str(error.value)


@pytest.mark.parametrize(
    ("operacion", "lugar"),
    [
        (OPERACION | {"id": "op-0101"}, "posición 1"),
        (OPERACION | {"id": "OP-0101\n"}, "posición 1"),
        (OPERACION | {"id": "OP-٠١٠١"}, "posición 1"),
        (OPERACION | {"id": 101}, "posición 1"),
        (OPERACION | {"estado": "rechazada"}, "OP-0101"),
        (OPERACION | {"estado": ["OK"]}, "OP-0101"),
        (OPERACION | {"trace": None}, "OP-0101"),
        (OPERACION | {"trace": {"id": "EV-1"}}, "OP-0101"),
        (OPERACION | {"trace": ["EV-1"]}, "OP-0101"),
        ("OP-0101", "posición 1"),
        (None, "posición 1"),
    ],
)
def test_valor_invalido_rechazado(tmp_path, operacion, lugar):
    with pytest.raises(DatosInvalidosError) as error:
        cargar_operaciones(escribir(tmp_path, [operacion]))
    assert lugar in str(error.value)


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("id", ""),
        ("id", 1),
        ("tipo", "transferencia"),
        ("emisor", "cliente"),
        ("emisor", None),
        ("codigo_motivo", "XX00"),
        ("codigo_motivo", ""),
        ("momento", "ayer"),
        ("momento", "2026-01-05T10:00:00"),
        ("momento", 1767618000),
    ],
)
def test_valor_invalido_en_evento_rechazado(tmp_path, campo, valor):
    operacion = OPERACION | {"trace": [EVENTO | {campo: valor}]}

    with pytest.raises(DatosInvalidosError) as error:
        cargar_operaciones(escribir(tmp_path, [operacion]))
    assert "OP-0101" in str(error.value)
    assert f"'{campo}'" in str(error.value)


@pytest.mark.parametrize(
    ("datos", "repetido"),
    [
        ([OPERACION, OPERACION], "OP-0101"),
        ([OPERACION | {"trace": [EVENTO, EVENTO]}], "EV-1"),
    ],
    ids=["operacion", "evento"],
)
def test_id_duplicado_rechazado(tmp_path, datos, repetido):
    ruta = escribir(tmp_path, datos)

    with pytest.raises(DatosInvalidosError) as error:
        cargar_operaciones(ruta)
    assert str(ruta) in str(error.value)
    assert "duplicado" in str(error.value)
    assert repetido in str(error.value)
