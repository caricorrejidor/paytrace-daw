import pytest

from app.diagnostico import ResultadoDiagnostico, resolver_pedido
from app.dominio import (
    CodigoMotivo,
    Diagnostico,
    EstadoOperacion,
    Evento,
    Operacion,
    TipoEvento,
)

SIN_FALLO = "La operación no tiene un fallo para investigar"
NO_CUBIERTO = "Caso no cubierto: esta versión todavía no lo diagnostica"

ORDEN = Evento("EV-1", TipoEvento.ORDEN_ENVIADA)
RECHAZO_AM04 = Evento("EV-2", TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04)
RECHAZO_AC01 = Evento("EV-2", TipoEvento.RECHAZO_DESTINO, CodigoMotivo.AC01)


@pytest.mark.parametrize("trace", [(ORDEN,), (ORDEN, RECHAZO_AM04), ()])
def test_operacion_ok_da_aviso_sin_fallo(trace):
    operacion = Operacion("OP-0101", EstadoOperacion.OK, trace)

    assert resolver_pedido(operacion) == ResultadoDiagnostico(None, SIN_FALLO)


@pytest.mark.parametrize(
    ("estado", "trace"),
    [
        (EstadoOperacion.FALLIDA, (ORDEN, RECHAZO_AC01)),
        (EstadoOperacion.PENDIENTE, (ORDEN,)),
    ],
    ids=["fallida_ac01", "pendiente"],
)
def test_caso_no_cubierto_da_aviso(estado, trace):
    operacion = Operacion("OP-0101", estado, trace)

    assert resolver_pedido(operacion) == ResultadoDiagnostico(None, NO_CUBIERTO)


def test_caso_cubierto_da_diagnostico_sin_aviso():
    operacion = Operacion(
        "OP-0101", EstadoOperacion.FALLIDA, (ORDEN, RECHAZO_AM04)
    )

    assert resolver_pedido(operacion) == ResultadoDiagnostico(
        Diagnostico(
            "fondos insuficientes",
            ("EV-2",),
            "Avisar al cliente que no tenía saldo. No se debitó nada",
            (),
        ),
        None,
    )
