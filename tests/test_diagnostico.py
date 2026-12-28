import pytest

from app.diagnostico import CasoNoCubiertoError, diagnosticar
from app.dominio import (
    CodigoMotivo,
    Diagnostico,
    EstadoOperacion,
    Evento,
    Operacion,
    TipoEvento,
)

# Eventos simulados. Los números de ID no siguen el orden de los traces, así se
# comprueba que las citas respetan el trace y no el ID.
ORDEN = Evento("EV-50", TipoEvento.ORDEN_ENVIADA)
AM04 = Evento("EV-40", TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04)
OTRO_AM04 = Evento("EV-15", TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04)
AC01 = Evento("EV-30", TipoEvento.RECHAZO_DESTINO, CodigoMotivo.AC01)
AB05 = Evento("EV-35", TipoEvento.RECHAZO_TIMEOUT, CodigoMotivo.AB05)
DEBITO = Evento("EV-60", TipoEvento.DEBITO_ORIGEN)
REVERSA = Evento("EV-20", TipoEvento.REVERSA_DEBITO)
ACREDITACION = Evento("EV-10", TipoEvento.ACREDITACION_DESTINO)
ORIGEN_CON_AC01 = Evento("EV-71", TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AC01)
DESTINO_CON_AM04 = Evento("EV-72", TipoEvento.RECHAZO_DESTINO, CodigoMotivo.AM04)
TIMEOUT_CON_AM04 = Evento("EV-73", TipoEvento.RECHAZO_TIMEOUT, CodigoMotivo.AM04)
ORIGEN_SIN_CODIGO = Evento("EV-74", TipoEvento.RECHAZO_ORIGEN)


def fallida(id_operacion: str, *trace: Evento) -> Operacion:
    return Operacion(id_operacion, EstadoOperacion.FALLIDA, trace)


FONDOS_INSUFICIENTES = [
    fallida("OP-0101", ORDEN, AM04),
    fallida("OP-0102", ORDEN, DESTINO_CON_AM04, AM04),
    fallida("OP-0103", ORDEN, AM04, ORIGEN_CON_AC01),
]

SIN_EVENTO_CLAVE = [
    fallida("OP-0201"),
    fallida("OP-0202", ORDEN),
    fallida("OP-0203", ORDEN, DEBITO, REVERSA),
    fallida("OP-0204", ORDEN, ORIGEN_CON_AC01),
    fallida("OP-0205", ORDEN, DESTINO_CON_AM04),
    fallida("OP-0206", ORDEN, TIMEOUT_CON_AM04),
    fallida("OP-0207", ORDEN, ORIGEN_SIN_CODIGO),
]

# Cada caso: operación y citas esperadas.
EVENTOS_CLAVE_EN_CONFLICTO = [
    (fallida("OP-0301", ORDEN, AM04, OTRO_AM04), ("EV-40", "EV-15")),
    (fallida("OP-0302", ORDEN, AM04, AC01), ("EV-40", "EV-30")),
    (fallida("OP-0303", ORDEN, AC01, AM04), ("EV-30", "EV-40")),
    (fallida("OP-0304", ORDEN, AB05, AC01), ("EV-35", "EV-30")),
    (fallida("OP-0305", ORDEN, AC01, REVERSA, AB05), ("EV-30", "EV-35")),
    (fallida("OP-0306", ORDEN, AM04, REVERSA, AC01), ("EV-40", "EV-30")),
]

AM04_CON_MOVIMIENTO = [
    (fallida("OP-0401", ORDEN, DEBITO, AM04), ("EV-60", "EV-40")),
    (fallida("OP-0402", ORDEN, AM04, DEBITO), ("EV-40", "EV-60")),
    (fallida("OP-0403", ORDEN, REVERSA, AM04), ("EV-20", "EV-40")),
    (fallida("OP-0404", ORDEN, AM04, REVERSA), ("EV-40", "EV-20")),
    (fallida("OP-0405", ORDEN, ACREDITACION, AM04), ("EV-10", "EV-40")),
    (fallida("OP-0406", ORDEN, AM04, ACREDITACION), ("EV-40", "EV-10")),
    (
        fallida("OP-0407", ORDEN, DEBITO, AM04, REVERSA, ACREDITACION),
        ("EV-60", "EV-40", "EV-20", "EV-10"),
    ),
]

SIN_FALLO = [
    Operacion("OP-0501", EstadoOperacion.OK, (ORDEN, DEBITO, ACREDITACION)),
    Operacion("OP-0502", EstadoOperacion.PENDIENTE, (ORDEN, DEBITO)),
]

OTRO_CODIGO = [
    fallida("OP-0601", ORDEN, DEBITO, AC01, REVERSA),
    fallida("OP-0602", ORDEN, DEBITO, AB05),
]

NO_CUBIERTAS = SIN_FALLO + OTRO_CODIGO
CUBIERTAS = (
    FONDOS_INSUFICIENTES
    + SIN_EVENTO_CLAVE
    + [operacion for operacion, _ in EVENTOS_CLAVE_EN_CONFLICTO + AM04_CON_MOVIMIENTO]
)


@pytest.mark.parametrize("operacion", FONDOS_INSUFICIENTES)
def test_am04_indica_causa_y_cita_el_rechazo(operacion):
    diagnostico = diagnosticar(operacion)

    assert diagnostico.causa == "fondos insuficientes"
    assert diagnostico.eventos_citados == ("EV-40",)


@pytest.mark.parametrize("operacion", FONDOS_INSUFICIENTES)
def test_am04_recomienda_y_deja_evidencia_vacia(operacion):
    diagnostico = diagnosticar(operacion)

    assert (
        diagnostico.recomendacion
        == "Avisar al cliente que no tenía saldo. No se debitó nada"
    )
    assert diagnostico.evidencia_recomendacion == ()


@pytest.mark.parametrize("operacion", SIN_EVENTO_CLAVE)
def test_sin_evento_clave_es_no_concluyente(operacion):
    assert diagnosticar(operacion) == Diagnostico(
        causa="no concluyente",
        eventos_citados=(),
        recomendacion="Pedir los logs del proveedor desde el último evento conocido",
        evidencia_recomendacion=(),
    )


@pytest.mark.parametrize(("operacion", "citas"), EVENTOS_CLAVE_EN_CONFLICTO)
def test_eventos_clave_en_conflicto_se_citan_en_orden(operacion, citas):
    assert diagnosticar(operacion) == Diagnostico(
        causa="no concluyente",
        eventos_citados=citas,
        recomendacion="Evidencia contradictoria: revisar manualmente los eventos citados",
        evidencia_recomendacion=(),
    )


@pytest.mark.parametrize(("operacion", "citas"), AM04_CON_MOVIMIENTO)
def test_am04_con_movimiento_de_dinero_es_no_concluyente(operacion, citas):
    assert diagnosticar(operacion) == Diagnostico(
        causa="no concluyente",
        eventos_citados=citas,
        recomendacion="Evidencia contradictoria: revisar manualmente los eventos citados",
        evidencia_recomendacion=(),
    )


@pytest.mark.parametrize("operacion", SIN_FALLO)
def test_operacion_sin_fallo_rechazada_por_caso_no_cubierto(operacion):
    with pytest.raises(CasoNoCubiertoError) as error:
        diagnosticar(operacion)

    assert str(error.value) == "caso no cubierto"


@pytest.mark.parametrize("operacion", OTRO_CODIGO)
def test_ac01_o_ab05_rechazada_por_caso_no_cubierto(operacion):
    with pytest.raises(CasoNoCubiertoError) as error:
        diagnosticar(operacion)

    assert str(error.value) == "caso no cubierto"


def pedir(operacion: Operacion) -> Diagnostico | str:
    """Devuelve el diagnóstico o, si el caso no está cubierto, el mensaje del error."""
    try:
        return diagnosticar(operacion)
    except CasoNoCubiertoError as error:
        return str(error)


@pytest.mark.parametrize("operacion", CUBIERTAS + NO_CUBIERTAS)
def test_cinco_pedidos_dan_el_mismo_resultado(operacion):
    resultados = [pedir(operacion) for _ in range(5)]

    assert resultados == [resultados[0]] * 5
    assert (resultados[0] == "caso no cubierto") == (operacion in NO_CUBIERTAS)
