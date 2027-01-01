from datetime import datetime

from app.bandeja import ResumenOperacion, resumir
from app.dominio import (
    CodigoMotivo,
    EstadoOperacion,
    Evento,
    Operacion,
    TipoEvento,
)

INICIO = datetime.fromisoformat("2026-01-05T09:00:00-03:00")
DESPUES = datetime.fromisoformat("2026-01-05T09:00:05-03:00")

ORDEN = Evento("EV-01", TipoEvento.ORDEN_ENVIADA, momento=INICIO)
AC01 = Evento("EV-02", TipoEvento.RECHAZO_DESTINO, CodigoMotivo.AC01, DESPUES)
AB05 = Evento("EV-03", TipoEvento.RECHAZO_TIMEOUT, CodigoMotivo.AB05, DESPUES)
OTRO_AB05 = Evento("EV-04", TipoEvento.RECHAZO_TIMEOUT, CodigoMotivo.AB05, DESPUES)
REVERSA = Evento("EV-05", TipoEvento.REVERSA_DEBITO, momento=DESPUES)


def fallida(*trace: Evento) -> Operacion:
    return Operacion("OP-0101", EstadoOperacion.FALLIDA, trace)


def test_resumen_con_codigos_distintos():
    # AC01 va antes que AB05: el orden es el del trace, no el alfabético.
    assert resumir(fallida(ORDEN, AC01, AB05, REVERSA)) == ResumenOperacion(
        id="OP-0101",
        estado=EstadoOperacion.FALLIDA,
        momento=INICIO,
        ultimo_evento=TipoEvento.REVERSA_DEBITO,
        codigos_motivo=(CodigoMotivo.AC01, CodigoMotivo.AB05),
    )


def test_resumen_no_repite_codigos():
    # Cuenta la primera aparición, aunque haya otro código en el medio.
    resumen = resumir(fallida(ORDEN, AB05, AC01, OTRO_AB05))

    assert resumen.codigos_motivo == (CodigoMotivo.AB05, CodigoMotivo.AC01)


def test_resumen_sin_codigos():
    resumen = resumir(fallida(ORDEN, REVERSA))

    assert resumen.ultimo_evento == TipoEvento.REVERSA_DEBITO
    assert resumen.codigos_motivo == ()


def test_resumen_con_evento_faltante():
    assert resumir(fallida()) == ResumenOperacion(
        id="OP-0101",
        estado=EstadoOperacion.FALLIDA,
        momento=None,
        ultimo_evento=None,
        codigos_motivo=(),
    )
