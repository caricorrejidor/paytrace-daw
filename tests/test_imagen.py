import difflib
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import uvicorn

from app.main import app

RAIZ = Path(__file__).resolve().parent.parent
DOCKERFILE = "Dockerfile"
DOCKERIGNORE = ".dockerignore"
COMPOSE = "compose.yaml"
CI = ".github/workflows/ci.yml"
# SHA y X reemplazan a lo que actualiza Dependabot. Python solo puede cambiar dentro de 3.12, y la
# igualdad de Node y uv con el CI la controla test_version_distinta_de_ci_rechazada.
DOCKERFILE_ESPERADO = r"""
FROM node:X-trixie-slim@sha256:SHA AS pantalla
WORKDIR /pantalla
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts
COPY frontend/index.html frontend/tsconfig.json frontend/vite.config.ts ./
COPY frontend/src/ src/
RUN npm run build
RUN mkdir licencias && cd node_modules && cp --parents \
    react/LICENSE react-dom/LICENSE scheduler/LICENSE vite/LICENSE.md \
    rolldown/LICENSE rolldown/THIRD-PARTY-LICENSE ../licencias/
FROM ghcr.io/astral-sh/uv:X@sha256:SHA AS uv
FROM python:3.12.X-slim-trixie@sha256:SHA AS base
FROM base AS servidor
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /construccion
COPY pyproject.toml uv.lock ./
ENV UV_PROJECT_ENVIRONMENT=/app/.venv UV_PYTHON_DOWNLOADS=never UV_COMPILE_BYTECODE=1
RUN uv sync --locked --no-dev
WORKDIR /app
COPY app/ app/
COPY --from=pantalla /pantalla/dist/ frontend/dist/
COPY LICENSE THIRD_PARTY_NOTICES.md ./
COPY --from=pantalla /pantalla/licencias/ licenses/
COPY frontend/src/fuentes/LICENSE-ibm-plex-sans.txt \
    frontend/src/fuentes/LICENSE-ibm-plex-mono.txt licenses/ibm-plex/
RUN chmod -R a+rX,go-w /app
FROM base
COPY --from=servidor /app /app
WORKDIR /app
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD ["python", "-c", \
    "from http.client import HTTPConnection; c = HTTPConnection('127.0.0.1', 8000, timeout=2); c.request('GET', '/api/operaciones'); raise SystemExit(c.getresponse().status != 200)"]
CMD [".venv/bin/python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""  # noqa: E501
DOCKERIGNORE_ESPERADO = """
*
!LICENSE
!THIRD_PARTY_NOTICES.md
!pyproject.toml
!uv.lock
!app/*.py
!app/datos/*.json
!frontend/package.json
!frontend/package-lock.json
!frontend/index.html
!frontend/tsconfig.json
!frontend/vite.config.ts
!frontend/src
**/*.test.*
**/.env*
**/__pycache__
"""
COMPOSE_ESPERADO = """
services:
  paytrace:
    build: .
    image: paytrace:local
    ports:
      - "127.0.0.1:8000:8000"
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    ipc: none
    tmpfs: ["/dev/mqueue:ro"]
"""
ESPERADOS = {
    DOCKERFILE: DOCKERFILE_ESPERADO,
    DOCKERIGNORE: DOCKERIGNORE_ESPERADO,
    COMPOSE: COMPOSE_ESPERADO,
}


def leer(archivo: str) -> str:
    ruta = RAIZ / archivo
    assert ruta.is_file(), f"Falta {archivo}"
    return ruta.read_text(encoding="utf-8")


def buscar_problemas(archivo: str, contenido: str) -> list[str]:
    """Compara el archivo completo con el esperado, sin comentarios ni líneas vacías.

    Solo quita líneas enteras: al final de una línea, Docker no reconoce comentarios. Conserva
    `# syntax=` y las otras directivas, porque cambian cómo se construye la imagen.
    """
    comentario = r"(?im)^\s*#(?!\s*(?:syntax|escape|check)\s*=).*$"
    texto = re.sub(comentario, "", contenido)
    texto = re.sub(r"@sha256:[0-9a-f]{64}\b", "@sha256:SHA", texto)
    texto = re.sub(r"(FROM (?:node|ghcr\.io/astral-sh/uv):)\d+\.\d+\.\d+(?=[-@])", r"\1X", texto)
    texto = re.sub(r"(FROM python:3\.12\.)\d+(?=-)", r"\1X", texto)
    lineas = [linea for linea in texto.splitlines() if linea.strip()]
    esperadas = ESPERADOS[archivo].strip().splitlines()
    return list(difflib.unified_diff(esperadas, lineas, "esperado", archivo, lineterm="", n=0))


def alterar(contenido: str, original: str, reemplazo: str) -> str:
    """Cambia la primera aparición y falla si no existe: una copia igual no prueba nada."""
    assert original in contenido, f"No se encontró {original!r}"
    return contenido.replace(original, reemplazo, 1)


def comprobar_rechazo(archivo: str, original: str, reemplazo: str) -> None:
    """El archivo real es el esperado y la copia alterada no."""
    contenido = leer(archivo)
    assert buscar_problemas(archivo, contenido) == []
    assert buscar_problemas(archivo, alterar(contenido, original, reemplazo)) != []


@pytest.mark.parametrize("imagen", ["node", "ghcr.io/astral-sh/uv", "python"])
def test_base_sin_version_inmutable_rechazada(imagen: str) -> None:
    fijada = re.search(rf"FROM ({imagen}:\S+)@sha256:\S+", leer(DOCKERFILE))
    assert fijada, f"{imagen} no está fijada por SHA-256"

    comprobar_rechazo(DOCKERFILE, fijada.group(), f"FROM {fijada[1]}")
    comprobar_rechazo(DOCKERFILE, fijada.group(), f"FROM {imagen}:latest")
    comprobar_rechazo(DOCKERFILE, fijada.group(), fijada.group()[:-1])
    # Una directiva también descarga una imagen, aunque parezca un comentario.
    comprobar_rechazo(DOCKERFILE, "FROM node", "# syntax=docker/dockerfile:1\nFROM node")


@pytest.mark.parametrize(
    ("archivo", "original", "reemplazo"),
    [
        (DOCKERIGNORE, "*\n!LICENSE\n", "!LICENSE\n"),
        (DOCKERIGNORE, "!uv.lock\n", "!uv.lock\n!daw\n"),
        (DOCKERIGNORE, "!app/*.py\n", "!app\n"),
        (DOCKERIGNORE, "**/*.test.*\n", ""),
        (DOCKERIGNORE, "**/.env*\n", ""),
        (DOCKERIGNORE, "**/__pycache__\n", "**/__pycache__\n!.git\n"),
        (DOCKERFILE, "COPY app/ app/\n", "COPY . .\n"),
        (DOCKERFILE, "USER 10001", "COPY tests/ tests/\nUSER 10001"),
        (DOCKERFILE, "USER 10001", "RUN apt-get update\nUSER 10001"),
        (DOCKERFILE, "uv sync --locked --no-dev", "uv sync --locked"),
        (DOCKERFILE, "npm ci --ignore-scripts", "npm install"),
    ],
)
def test_archivo_no_permitido_rechazado(archivo: str, original: str, reemplazo: str) -> None:
    comprobar_rechazo(archivo, original, reemplazo)
    # Docker lo usaría en lugar de .dockerignore.
    assert not (RAIZ / "Dockerfile.dockerignore").exists()


@pytest.mark.parametrize(
    ("archivo", "original", "reemplazo"),
    [
        (DOCKERFILE, "USER 10001:10001\n", ""),
        (DOCKERFILE, "USER 10001:10001\n", "USER root\n"),
        (DOCKERFILE, "chmod -R a+rX,go-w /app", "chmod -R a+rwX /app"),
        (COMPOSE, '"127.0.0.1:8000:8000"', '"8000:8000"'),
        (COMPOSE, '"127.0.0.1:8000:8000"', '"127.0.0.1:8001:8000"'),
        (COMPOSE, "    read_only: true\n", ""),
        (COMPOSE, "    cap_drop: [ALL]\n", ""),
        (COMPOSE, "    cap_drop: [ALL]\n", "    cap_drop: [ALL]\n    cap_add: [SYS_ADMIN]\n"),
        (COMPOSE, '    security_opt: ["no-new-privileges:true"]\n', ""),
        (COMPOSE, "    ipc: none\n", ""),
        (COMPOSE, '    tmpfs: ["/dev/mqueue:ro"]\n', ""),
        (COMPOSE, "/dev/mqueue:ro", "/dev/mqueue"),
        (COMPOSE, "    ipc: none\n", "    ipc: none\n    privileged: true\n"),
        (COMPOSE, "    ipc: none\n", "    ipc: none\n    user: root\n"),
        (COMPOSE, "    ipc: none\n", "    ipc: none\n    volumes: ['.:/app']\n"),
    ],
)
def test_restriccion_faltante_rechazada(archivo: str, original: str, reemplazo: str) -> None:
    comprobar_rechazo(archivo, original, reemplazo)
    # Compose lo sumaría solo, sin nombrarlo en el comando.
    assert list(RAIZ.glob("*compose.override.y*ml")) == []


def correr_healthcheck(puerto: int) -> subprocess.CompletedProcess[str]:
    """Corre el comando real de la imagen, cambiando solo el puerto."""
    dockerfile = leer(DOCKERFILE).replace("\\\n", "")
    healthcheck = re.search(r"^HEALTHCHECK .*?CMD (\[.*\])$", dockerfile, re.MULTILINE)
    assert healthcheck, "El Dockerfile no tiene un healthcheck"
    *inicio, codigo = json.loads(healthcheck[1])
    assert codigo.count("8000") == 1
    entorno = os.environ | {
        # `python` debe ser el del proyecto, y el comando debe ignorar el proxy.
        "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}",
        "http_proxy": "http://127.0.0.1:1",
        "no_proxy": "",
    }
    return subprocess.run(
        [*inicio, codigo.replace("8000", str(puerto))],
        env=entorno,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


@contextmanager
def abrir_puerto() -> Iterator[socket.socket]:
    """Reserva un puerto libre, que rechaza conexiones hasta que alguien lo escuche."""
    with socket.socket() as conexion:
        conexion.bind(("127.0.0.1", 0))
        yield conexion


def test_estado_sano_con_la_aplicacion() -> None:
    servidor = uvicorn.Server(uvicorn.Config(app, log_level="error"))
    with abrir_puerto() as conexion:
        hilo = threading.Thread(target=servidor.run, args=([conexion],), daemon=True)
        hilo.start()
        try:
            limite = time.monotonic() + 10
            while not servidor.started and time.monotonic() < limite:
                time.sleep(0.05)
            assert servidor.started, "La aplicación no inició"
            resultado = correr_healthcheck(conexion.getsockname()[1])
        finally:
            servidor.should_exit = True
            hilo.join(timeout=10)

    assert resultado.returncode == 0, resultado.stderr


def test_estado_con_error_sin_respuesta() -> None:
    with abrir_puerto() as conexion:
        puerto = conexion.getsockname()[1]
        cerrado = correr_healthcheck(puerto)
        conexion.listen()
        colgado = correr_healthcheck(puerto)

    assert cerrado.returncode == 1
    assert "ConnectionRefusedError" in cerrado.stderr
    assert colgado.returncode == 1
    assert "TimeoutError" in colgado.stderr

    pedidos = []

    class ConError(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            pedidos.append(self.path)
            self.send_response(500)
            self.end_headers()

        def log_message(self, *_: object) -> None:
            """Evita escribir en la salida de los tests."""

    with HTTPServer(("127.0.0.1", 0), ConError) as servidor:
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        con_error = correr_healthcheck(servidor.server_port)
        servidor.shutdown()
        hilo.join(timeout=10)

    assert pedidos == ["/api/operaciones"]
    assert con_error.returncode == 1


def buscar_versiones_distintas(dockerfile: str, ci: str) -> list[str]:
    """Compara la versión de cada herramienta en la imagen con todas las del CI."""
    herramientas = {
        "Node": (r"^FROM node:([\d.]+)-", r"^ +node-version: (\S+)$"),
        "uv": (r"^FROM ghcr\.io/astral-sh/uv:([\d.]+)@", r"^ +version: (\S+)$"),
    }
    problemas = []
    for nombre, (en_imagen, en_ci) in herramientas.items():
        imagen = re.findall(en_imagen, dockerfile, re.MULTILINE)
        controles = set(re.findall(en_ci, ci, re.MULTILINE))
        if len(imagen) != 1 or controles != set(imagen):
            problemas.append(f"{nombre}: imagen {imagen}, CI {sorted(controles)}")
    return problemas


@pytest.mark.parametrize(
    ("herramienta", "en_imagen", "en_ci"),
    [("Node", "FROM node:", "node-version: "), ("uv", "astral-sh/uv:", " version: ")],
)
def test_version_distinta_de_ci_rechazada(herramienta: str, en_imagen: str, en_ci: str) -> None:
    dockerfile, ci = leer(DOCKERFILE), leer(CI)
    assert buscar_versiones_distintas(dockerfile, ci) == []

    otra_imagen = alterar(dockerfile, en_imagen, f"{en_imagen}9")
    otro_ci = alterar(ci, en_ci, f"{en_ci}9")
    for problemas in (
        buscar_versiones_distintas(otra_imagen, ci),
        buscar_versiones_distintas(dockerfile, otro_ci),
    ):
        assert [problema.split(":")[0] for problema in problemas] == [herramienta]
