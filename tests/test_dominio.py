from dataclasses import FrozenInstanceError

import pytest

from app.dominio import CodigoMotivo, EstadoOperacion, Evento, Operacion, TipoEvento


def test_operacion_es_inmutable():
    evento = Evento("EV-1", TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04)
    operacion = Operacion("OP-0001", EstadoOperacion.FALLIDA, (evento,))

    with pytest.raises(FrozenInstanceError):
        operacion.estado = EstadoOperacion.OK
    with pytest.raises(FrozenInstanceError):
        operacion.trace[0].codigo_motivo = None


def test_codigo_motivo_desconocido_rechazado():
    with pytest.raises(ValueError):
        CodigoMotivo("XX00")
