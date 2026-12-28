from app.dominio import (
    CodigoMotivo,
    Diagnostico,
    EstadoOperacion,
    Operacion,
    TipoEvento,
)

FONDOS_INSUFICIENTES = "fondos insuficientes"
NO_CONCLUYENTE = "no concluyente"

AVISAR_SIN_SALDO = "Avisar al cliente que no tenía saldo. No se debitó nada"
PEDIR_LOGS = "Pedir los logs del proveedor desde el último evento conocido"
REVISAR_EVENTOS = "Evidencia contradictoria: revisar manualmente los eventos citados"

EVENTOS_CLAVE = {
    (TipoEvento.RECHAZO_ORIGEN, CodigoMotivo.AM04),
    (TipoEvento.RECHAZO_DESTINO, CodigoMotivo.AC01),
    (TipoEvento.RECHAZO_TIMEOUT, CodigoMotivo.AB05),
}
MOVIMIENTOS_DE_DINERO = {
    TipoEvento.DEBITO_ORIGEN,
    TipoEvento.REVERSA_DEBITO,
    TipoEvento.ACREDITACION_DESTINO,
}


class CasoNoCubiertoError(Exception):
    def __init__(self) -> None:
        super().__init__("caso no cubierto")


def diagnosticar(operacion: Operacion) -> Diagnostico:
    if operacion.estado != EstadoOperacion.FALLIDA:
        raise CasoNoCubiertoError

    claves = [e for e in operacion.trace if (e.tipo, e.codigo_motivo) in EVENTOS_CLAVE]
    if not claves:
        return Diagnostico(NO_CONCLUYENTE, (), PEDIR_LOGS, ())
    if len(claves) > 1:
        citas = tuple(e.id for e in claves)
        return Diagnostico(NO_CONCLUYENTE, citas, REVISAR_EVENTOS, ())

    clave = claves[0]
    if clave.codigo_motivo != CodigoMotivo.AM04:
        raise CasoNoCubiertoError

    # El AM04 y los movimientos de dinero, en el orden del trace.
    citas = tuple(
        e.id
        for e in operacion.trace
        if e is clave or e.tipo in MOVIMIENTOS_DE_DINERO
    )
    if len(citas) > 1:
        return Diagnostico(NO_CONCLUYENTE, citas, REVISAR_EVENTOS, ())

    return Diagnostico(FONDOS_INSUFICIENTES, citas, AVISAR_SIN_SALDO, ())
