from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles

from app.almacenamiento import RUTA_OPERACIONES, cargar_operaciones
from app.bandeja import ResumenOperacion, resumir
from app.diagnostico import ResultadoDiagnostico, resolver_pedido
from app.dominio import FORMATO_ID, Operacion

CARPETA_WEB = Path(__file__).parent.parent / "frontend" / "dist"

ID_INVALIDO = "Ingresá un ID con formato OP-0000"
NO_ENCONTRADA = "Operación no encontrada"

ENCABEZADOS_DE_SEGURIDAD = {
    "Content-Security-Policy": (
        "default-src 'self'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
}


def crear_app(operaciones: dict[str, Operacion], carpeta_web: Path) -> FastAPI:
    # Sin openapi_url tampoco existen /docs ni /redoc.
    app = FastAPI(title="PayTrace", openapi_url=None)

    @app.middleware("http")
    async def agregar_encabezados(
        pedido: Request, continuar: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        respuesta = await continuar(pedido)
        respuesta.headers.update(ENCABEZADOS_DE_SEGURIDAD)
        return respuesta

    def buscar_operacion(id: str = "") -> Operacion:
        if not FORMATO_ID.fullmatch(id):
            raise HTTPException(422, ID_INVALIDO)
        if id not in operaciones:
            raise HTTPException(404, NO_ENCONTRADA)
        return operaciones[id]

    OperacionPedida = Annotated[Operacion, Depends(buscar_operacion)]

    @app.get("/api/operaciones")
    def listar_operaciones() -> list[ResumenOperacion]:
        return [resumir(operacion) for operacion in operaciones.values()]

    @app.get("/api/operacion")
    def consultar_operacion(operacion: OperacionPedida) -> Operacion:
        return operacion

    @app.get("/api/diagnostico")
    def pedir_diagnostico(operacion: OperacionPedida) -> ResultadoDiagnostico:
        return resolver_pedido(operacion)

    # Al final, para que "/" no tape las rutas de la API. Sin compilar, la
    # carpeta no existe y StaticFiles impediría iniciar la aplicación.
    if carpeta_web.is_dir():
        app.mount("/", StaticFiles(directory=carpeta_web, html=True))

    return app


app = crear_app(cargar_operaciones(RUTA_OPERACIONES), CARPETA_WEB)
