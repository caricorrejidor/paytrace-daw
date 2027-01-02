"""Prueba scripts/probar_contenedor.py sin Docker ni red: un ejecutor falso hace de Docker."""

import hashlib
import io
import json
import os
import runpy
import subprocess
import sys
import tarfile
import threading
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib import import_module
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parent.parent
BASE = f"python:3.12.16-slim-trixie@sha256:{'a' * 64}"
PAQUETES = "app/.venv/lib/python3.12/site-packages"
PAGINA = (
    b'<script src="/assets/index-AAAAAAAA.js"></script>'
    b'<link href="/assets/index-BBBBBBBB.css"><div id="root"></div>'
)
FUENTE = "/assets/ibm-plex-sans-latin-400-normal-CCCCCCCC.woff2"
DIAGNOSTICO = {
    "diagnostico": {
        "causa": "fondos insuficientes",
        "eventos_citados": ["EV-0102"],
        "recomendacion": "Avisar al cliente que no tenía saldo. No se debitó nada",
        "evidencia_recomendacion": [],
    },
    "aviso": None,
}
LISTA = [{"id": f"OP-000{numero}"} for numero in range(1, 6)]
RESPUESTAS = {
    "/": (200, PAGINA),
    "/assets/index-AAAAAAAA.js": (200, b"js"),
    "/assets/index-BBBBBBBB.css": (200, f"url({FUENTE})".encode()),
    FUENTE: (200, b"woff2"),
    "/api/operaciones": (200, json.dumps(LISTA).encode()),
    "/api/diagnostico?id=OP-0001": (200, json.dumps(DIAGNOSTICO).encode()),
}
PROCESO = {
    "Name": ["python"],
    "Uid": ["10001"] * 4,
    "Gid": ["10001"] * 4,
    "Groups": ["10001"],
    "NoNewPrivs": ["1"],
} | {campo: ["0" * 16] for campo in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")}


class Elemento(tarfile.TarInfo):
    """Una entrada del sistema de archivos, junto con su contenido."""

    contenido = b""


Archivos = dict[str, Elemento]


def cargar_script() -> ModuleType:
    """Se importa dentro de cada test, para que un módulo faltante no corte la recolección."""
    return import_module("scripts.probar_contenedor")


def elemento(contenido: bytes | None = b"texto", **cambios: Any) -> Elemento:
    """Un archivo con su contenido, o una carpeta si no tiene. Ambos son del administrador."""
    info = Elemento()
    info.type = tarfile.DIRTYPE if contenido is None else tarfile.REGTYPE
    info.mode = 0o755 if contenido is None else 0o644
    info.size = len(contenido or b"")
    info.contenido = contenido or b""
    for campo, valor in cambios.items():
        setattr(info, campo, valor)
    return info


def enlace(destino: str) -> Elemento:
    return elemento(b"", type=tarfile.SYMTYPE, mode=0o777, linkname=destino)


def con_carpetas(archivos: Archivos) -> Archivos:
    """Suma las carpetas de cada archivo, que Docker también exporta."""
    for ruta in list(archivos):
        for carpeta in Path(ruta).parents[:-1]:
            archivos.setdefault(carpeta.as_posix(), elemento(None))
    return archivos


def archivos_de_la_base() -> Archivos:
    return con_carpetas(
        {
            "etc/passwd": elemento(),
            "etc/mtab": enlace("/proc/mounts"),
            "usr/local/lib/python3.12/LICENSE.txt": elemento(),
        }
    )


def archivos_de_la_imagen() -> Archivos:
    registro = (
        "fast_api.py,,\nfast_api-1.0.dist-info/RECORD,,\nfast_api/tests/test_x.py,,\n"
        "fast_api-1.0.dist-info/licenses/LICENSE,,\n../../../bin/fastapi,,\n"
    )
    rutas = [
        "app/LICENSE",
        "app/app/main.py",
        "app/app/datos/operaciones.json",
        "app/frontend/dist/index.html",
        "app/frontend/dist/assets/index-AAAAAAAA.js",
        "app/frontend/dist/assets/ibm-plex-sans-latin-400-normal-Cv_X4p-o.woff2",
        "app/licenses/ibm-plex/LICENSE-ibm-plex-sans.txt",
        "app/licenses/ibm-plex/LICENSE-ibm-plex-mono.txt",
        "app/licenses/react/LICENSE",
        "app/licenses/react-dom/LICENSE",
        "app/licenses/scheduler/LICENSE",
        "app/licenses/rolldown/LICENSE",
        "app/licenses/rolldown/THIRD-PARTY-LICENSE",
        "app/licenses/vite/LICENSE.md",
        "app/.venv/pyvenv.cfg",
        "app/.venv/bin/activate",
        "app/.venv/bin/fastapi",
        f"{PAQUETES}/fast_api.py",
        f"{PAQUETES}/fast_api/tests/test_x.py",
        f"{PAQUETES}/__pycache__/fast_api.cpython-312.pyc",
        f"{PAQUETES}/fast_api-1.0.dist-info/licenses/LICENSE",
    ]
    archivos = archivos_de_la_base() | {ruta: elemento() for ruta in rutas}
    archivos["app/THIRD_PARTY_NOTICES.md"] = elemento(b"| `fast-api` | Titular | MIT |\n")
    archivos[f"{PAQUETES}/fast_api-1.0.dist-info/RECORD"] = elemento(registro.encode())
    archivos["app/.venv/lib64"] = enlace("lib")
    return con_carpetas(archivos)


def escribir_tar(destino: str, archivos: Archivos) -> None:
    with tarfile.open(destino, "w") as tar:
        for ruta, info in archivos.items():
            info.name = ruta
            tar.addfile(info, io.BytesIO(info.contenido))


class DockerFalso:
    """Hace de Docker: anota cada comando y responde como si el contenedor estuviera bien."""

    def __init__(self, **cambios: Any) -> None:
        self.imagen: Archivos = cambios.pop("imagen", archivos_de_la_imagen())
        self.base: Archivos = cambios.pop("base", archivos_de_la_base())
        self.sonda = {"procesos": {"1": PROCESO}, "con_escritura": [], "sin_revisar": []}
        self.sonda |= cambios.pop("sonda", {})
        self.puertos: Any = {"8000/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8000"}]}
        self.puertos = cambios.pop("puertos", self.puertos)
        # Por subcomando: un código de error, o la excepción que lanza.
        self.fallas: dict[str, int | BaseException] = cambios.pop("fallas", {})
        assert not cambios, cambios
        self.comandos: list[list[str]] = []
        self.creados: dict[str, str] = {}

    def __call__(self, comando: list[str], limite: int) -> Any:
        assert comando[0] == "docker"
        assert 0 < limite < 600
        self.comandos.append(comando)
        pedido = self.nombrar(comando)
        falla = self.fallas.get(pedido, 0)
        if isinstance(falla, BaseException):
            raise falla
        salida = "" if falla else self.responder(pedido, comando)
        return cargar_script().Resultado(falla, salida, f"falló {pedido}" if falla else "")

    @staticmethod
    def nombrar(comando: list[str]) -> str:
        if comando[1] != "compose":
            return comando[1]
        assert comando[2:4] == ["--project-name", "paytrace-control"]
        assert comando[4] == "--file"
        return comando[6]

    def responder(self, pedido: str, comando: list[str]) -> str:
        if pedido == "create":
            self.creados[comando[comando.index("--name") + 1]] = comando[-1]
        elif pedido == "export":
            archivos = {"paytrace:local": self.imagen, BASE: self.base}[self.creados[comando[-1]]]
            escribir_tar(comando[comando.index("--output") + 1], archivos)
        respuestas = {
            "inspect": json.dumps(self.puertos),
            "exec": json.dumps(self.sonda),
            "logs": "registro de la aplicación",
        }
        return respuestas.get(pedido, "")

    def pedidos(self) -> list[str]:
        return [self.nombrar(comando) for comando in self.comandos]


@pytest.fixture
def raiz(tmp_path: Path) -> Path:
    (tmp_path / "Dockerfile").write_text(
        f"FROM node:22@sha256:{'b' * 64} AS pantalla\nFROM {BASE} AS base\nFROM base\n"
    )
    return tmp_path


def correr(raiz: Path, docker: DockerFalso, **respuestas: Any) -> int:
    """Corre el script. `respuestas` cambia lo que contesta la aplicación, por ruta."""
    contestar = RESPUESTAS | respuestas.get("cambios", {})
    return cargar_script().main(raiz, docker, lambda ruta: contestar[ruta])


def comprobar_problemas(
    raiz: Path, capsys: pytest.CaptureFixture[str], docker: DockerFalso, *textos: str, **mas: Any
) -> None:
    """El script informa exactamente esos problemas, muestra el registro, limpia y da error."""
    assert correr(raiz, docker, **mas) == 1
    captura = capsys.readouterr()
    problemas = [linea for linea in captura.err.splitlines() if linea.startswith("- ")]
    for texto in textos:
        assert any(texto in problema for problema in problemas), (texto, problemas)
    assert len(problemas) == len(textos), problemas
    assert "registro de la aplicación" in captura.out
    comprobar_limpieza(docker)


def comprobar_limpieza(docker: DockerFalso) -> None:
    """Lo último es borrar lo propio, y nada borra la imagen."""
    pedidos = docker.pedidos()
    assert sorted(pedidos[-2:]) == ["down", "rm"]
    baja = next(comando for comando in reversed(docker.comandos) if "down" in comando)
    assert "--volumes" in baja
    borrado = next(comando for comando in reversed(docker.comandos) if comando[1] == "rm")
    assert set(docker.creados) <= set(borrado[3:])
    assert all(nombre.startswith("paytrace-control-") for nombre in borrado[3:])
    assert not any({"--rmi", "rmi", "image", "prune"} & set(c) for c in docker.comandos)


def test_contenedor_correcto_aprobado(raiz: Path, capsys: pytest.CaptureFixture[str]) -> None:
    docker = DockerFalso()

    assert correr(raiz, docker) == 0

    captura = capsys.readouterr()
    assert captura.err == ""
    assert "cumple" in captura.out
    comprobar_limpieza(docker)
    pedidos = docker.pedidos()
    # Primero borra lo que haya dejado una corrida cortada.
    assert pedidos[:4] == ["version", "down", "rm", "build"]
    assert pedidos.index("build") < pedidos.index("up") < pedidos.index("inspect")
    inicio = docker.comandos[pedidos.index("up")]
    assert {"--no-build", "--force-recreate"} <= set(inicio)
    assert " ".join(inicio[-3:]) == "--wait --wait-timeout 60"
    sonda = docker.comandos[pedidos.index("exec")]
    assert sonda[3:6] == ["python", "-I", "-c"]
    assert sorted(docker.creados.values()) == sorted(["paytrace:local", BASE])

    # El proyecto real: su Dockerfile tiene una base para comparar.
    base = cargar_script().leer_base((RAIZ / "Dockerfile").read_text(encoding="utf-8"))
    assert base.startswith("python:3.12.")
    assert "@sha256:" in base


def test_estilos_que_se_nombran_entre_si(raiz: Path) -> None:
    """Cada archivo se pide una sola vez, aunque los estilos se citen a sí mismos."""
    estilos = "/assets/index-BBBBBBBB.css"
    contestar = RESPUESTAS | {estilos: (200, f"{estilos} {FUENTE} {FUENTE}".encode())}
    pedidas: list[str] = []

    def pedir(ruta: str) -> tuple[int, bytes]:
        assert ruta not in pedidas, f"{ruta} se pidió dos veces"
        pedidas.append(ruta)
        return contestar[ruta]

    assert cargar_script().main(raiz, DockerFalso(), pedir) == 0
    assert set(pedidas) == set(RESPUESTAS)


def test_pedir_a_la_aplicacion(monkeypatch: pytest.MonkeyPatch) -> None:
    """El pedido real devuelve código y contenido, también con un error y con un proxy."""

    class Servidor(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200 if self.path == "/" else 404)
            self.end_headers()
            self.wfile.write(self.path.encode())

        def log_message(self, *_: object) -> None:
            """Evita escribir en la salida de los tests."""

    monkeypatch.setenv("http_proxy", "http://127.0.0.1:1")
    with HTTPServer(("127.0.0.1", 0), Servidor) as servidor:
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        pedir = cargar_script().pedir
        assert pedir("/", servidor.server_port) == (200, b"/")
        assert pedir("/otra", servidor.server_port) == (404, b"/otra")
        servidor.shutdown()
        hilo.join(timeout=10)


@pytest.mark.parametrize(
    ("ruta", "respuesta", "problema"),
    [
        ("/", (500, PAGINA), "/ respondió 500"),
        ("/", (200, b"<h1>Otra</h1>"), "página"),
        ("/", (200, PAGINA.replace(b"index-BBBBBBBB.css", b"")), "página"),
        ("/assets/index-AAAAAAAA.js", (404, b""), "/assets/index-AAAAAAAA.js respondió 404"),
        ("/assets/index-AAAAAAAA.js", (200, b""), "/assets/index-AAAAAAAA.js está vacío"),
        (FUENTE, (404, b""), f"{FUENTE} respondió 404"),
        ("/api/operaciones", (500, b""), "/api/operaciones respondió 500"),
        ("/api/operaciones", (200, json.dumps(LISTA[:4]).encode()), "operaciones"),
        ("/api/operaciones", (200, json.dumps([*LISTA, LISTA[0]]).encode()), "operaciones"),
        ("/api/operaciones", (200, b"{}"), "operaciones"),
        ("/api/operaciones", (200, b"[1]"), "operaciones"),
        ("/api/operaciones", (200, b"no es JSON"), "operaciones"),
        ("/api/diagnostico?id=OP-0001", (404, b"{}"), "OP-0001 respondió 404"),
        (
            "/api/diagnostico?id=OP-0001",
            (200, json.dumps(DIAGNOSTICO | {"aviso": "otro"}).encode()),
            "diagnóstico",
        ),
        ("/api/diagnostico?id=OP-0001", (200, b"{}"), "diagnóstico"),
    ],
)
def test_respuesta_invalida_rechazada(
    ruta: str,
    respuesta: tuple[int, bytes],
    problema: str,
    raiz: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    comprobar_problemas(raiz, capsys, DockerFalso(), problema, cambios={ruta: respuesta})


@pytest.mark.parametrize("error", [ConnectionRefusedError("rechazada"), HTTPException("cortada")])
def test_aplicacion_sin_respuesta_rechazada(
    error: Exception, raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def pedir(_: str) -> tuple[int, bytes]:
        raise error

    assert cargar_script().main(raiz, DockerFalso(), pedir) == 1
    assert str(error) in capsys.readouterr().err


ABIERTO = [{"HostIp": "0.0.0.0", "HostPort": "8000"}]
LOCAL = [{"HostIp": "127.0.0.1", "HostPort": "8000"}]


@pytest.mark.parametrize(
    ("cambios", "problema"),
    [
        *(
            ({"sonda": {"procesos": {"1": PROCESO, "7": PROCESO | cambio}}}, f"proceso 7{texto}")
            for cambio, texto in [
                ({"Uid": ["0"] * 4}, " (python) corre con"),
                ({"Uid": ["10001", "10001", "0", "10001"]}, " (python) corre con"),
                ({"Gid": ["0"] * 4}, " (python) corre con"),
                ({"Groups": ["10001", "0"]}, " (python) corre con"),
                ({"CapEff": ["0000000000000400"]}, " (python) tiene capacidades: CapEff"),
                ({"CapBnd": ["00000000a80425fb"]}, " (python) tiene capacidades: CapBnd"),
                ({"NoNewPrivs": ["0"]}, " (python) puede obtener privilegios"),
            ]
        ),
        ({"sonda": {"procesos": {}}}, "proceso principal"),
        ({"sonda": {"con_escritura": ["/dev/mqueue"]}}, "/dev/mqueue"),
        ({"sonda": {"sin_revisar": ["/oculta"]}}, "/oculta"),
        ({"puertos": {"8000/tcp": ABIERTO}}, "0.0.0.0"),
        ({"puertos": {"8000/tcp": LOCAL + ABIERTO}}, "0.0.0.0"),
        ({"puertos": {"8000/tcp": LOCAL, "9000/tcp": LOCAL}}, "9000/tcp"),
        ({"puertos": {}}, "{}"),
    ],
)
def test_privilegio_no_autorizado_rechazado(
    cambios: dict[str, Any], problema: str, raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    comprobar_problemas(raiz, capsys, DockerFalso(**cambios), problema)


def test_sonda_real(tmp_path: Path) -> None:
    """La sonda que corre en el contenedor, contra una carpeta que hace de raíz."""
    procesos = tmp_path / "proc"
    (procesos / "7").mkdir(parents=True)
    (procesos / "7" / "status").write_text("Name:\tuna app\nUid:\t10001\t0\nGroups:\t \n")
    # Un proceso que terminó mientras la sonda lo leía.
    (procesos / "8").mkdir()
    (tmp_path / "sys").mkdir()
    for carpeta, permisos in {"cerrada/abierta": 0o755, "ilegible": 0o300, "ajena": 0o000}.items():
        (tmp_path / carpeta).mkdir(parents=True)
        (tmp_path / carpeta).chmod(permisos)
    (tmp_path / "cerrada").chmod(0o555)
    try:
        proceso = subprocess.run(
            [sys.executable, "-I", "-c", cargar_script().SONDA, str(tmp_path)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    finally:
        for carpeta in ("cerrada", "ilegible", "ajena"):
            (tmp_path / carpeta).chmod(0o755)

    assert proceso.returncode == 0, proceso.stderr
    assert json.loads(proceso.stdout) == {
        "procesos": {"7": {"Name": ["una", "app"], "Uid": ["10001", "0"], "Groups": []}},
        "con_escritura": [str(tmp_path), str(tmp_path / "cerrada/abierta")],
        "sin_revisar": [str(tmp_path / "ilegible")],
    }
    # No deja nada de lo que escribió para probar.
    assert os.listdir(tmp_path / "cerrada/abierta") == []


AGREGADOS = {
    "app/.env": elemento(),
    "app/app/datos/.env": elemento(),
    "app/app/test_x.py": elemento(),
    "app/app/__pycache__": elemento(None),
    "app/tests/test_api.py": elemento(),
    "app/daw/tickets/FEAT-006/state.json": elemento(),
    "app/frontend/dist/assets/App.test.js": elemento(),
    "app/frontend/dist/assets/index-AAAAAAAA.js.map": elemento(),
    "app/.venv/.env": elemento(),
    f"{PAQUETES}/.env": elemento(),
    f"{PAQUETES}/otro.py": elemento(),
    f"{PAQUETES}/__pycache__/otro.cpython-312.pyc": elemento(),
    # Nombres permitidos, pero que no son un archivo común ni el enlace esperado.
    "app/app/dominio.py": enlace("/etc/passwd"),
    "app/.venv/bin/python": enlace("/tmp/python"),
    "app/app": elemento(None, mode=0o777),
    "app/app/main.py": elemento(uid=10001),
    "app/app/bandeja.py": elemento(mode=0o664),
    "app/app/diagnostico.py": elemento(gid=10001),
    "app/app/almacenamiento.py": elemento(mode=0o646),
    "etc/nuevo": elemento(),
    "aplicacion": elemento(None),
}
CAMBIADOS = {
    "contenido": elemento(b"otros"),
    "permisos": elemento(mode=0o666),
    "dueño": elemento(uid=10001),
    "grupo": elemento(gid=10001),
    "tipo": enlace("/etc/shadow"),
    "capacidad": elemento(pax_headers={"SCHILY.xattr.security.capability": "red"}),
}


@pytest.mark.parametrize("ruta", AGREGADOS)
def test_archivo_de_mas_rechazado(
    ruta: str, raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    imagen = archivos_de_la_imagen() | {ruta: AGREGADOS[ruta]}

    assert correr(raiz, DockerFalso(imagen=imagen)) == 1
    assert f"/{ruta}" in capsys.readouterr().err


@pytest.mark.parametrize("cambio", CAMBIADOS)
def test_archivo_del_sistema_cambiado_rechazado(
    cambio: str, raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    imagen = archivos_de_la_imagen() | {"etc/passwd": CAMBIADOS[cambio]}
    comprobar_problemas(raiz, capsys, DockerFalso(imagen=imagen), "cambiado: /etc/passwd")

    # Borrado: está en la base y no en la imagen.
    sin_archivo = archivos_de_la_imagen()
    del sin_archivo["etc/passwd"]
    comprobar_problemas(raiz, capsys, DockerFalso(imagen=sin_archivo), "borrado: /etc/passwd")


@pytest.mark.parametrize(
    "ruta",
    [
        "app/LICENSE",
        "app/licenses/react/LICENSE",
        "app/licenses/react-dom/LICENSE",
        "app/licenses/scheduler/LICENSE",
        "app/licenses/vite/LICENSE.md",
        "app/licenses/rolldown/LICENSE",
        "app/licenses/rolldown/THIRD-PARTY-LICENSE",
        "app/licenses/ibm-plex/LICENSE-ibm-plex-sans.txt",
        "app/licenses/ibm-plex/LICENSE-ibm-plex-mono.txt",
        f"{PAQUETES}/fast_api-1.0.dist-info/licenses/LICENSE",
        "usr/local/lib/python3.12/LICENSE.txt",
    ],
)
def test_licencia_faltante_en_la_imagen(
    ruta: str, raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    buscada = "fast_api-1.0" if ruta.startswith(PAQUETES) else f"/{ruta}"
    for imagen in (archivos_de_la_imagen(), archivos_de_la_imagen() | {ruta: elemento(b"")}):
        if imagen[ruta].size:
            del imagen[ruta]
        base = {nombre: info for nombre, info in imagen.items() if f"{nombre}/"[:4] != "app/"}
        docker = DockerFalso(imagen=imagen, base=base)
        comprobar_problemas(raiz, capsys, docker, f"licencia: {buscada}")


def test_paquete_sin_atribucion_rechazado(
    raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    notas = "app/THIRD_PARTY_NOTICES.md"
    sin_fila = archivos_de_la_imagen() | {notas: elemento(b"Se nombra `fast-api`.\n")}
    comprobar_problemas(raiz, capsys, DockerFalso(imagen=sin_fila), "fast-api")

    sin_notas = archivos_de_la_imagen()
    del sin_notas[notas]
    comprobar_problemas(raiz, capsys, DockerFalso(imagen=sin_notas), f"/{notas}", "fast-api")

    # Sin paquetes a la vista, no hay nada comprobado.
    sin_paquetes = {
        ruta: info for ruta, info in archivos_de_la_imagen().items() if PAQUETES not in ruta
    }
    del sin_paquetes["app/.venv/bin/fastapi"]
    vacia = {"app/.venv/lib": elemento(None)}
    comprobar_problemas(
        raiz, capsys, DockerFalso(imagen=sin_paquetes | vacia), PAQUETES
    )


@pytest.mark.parametrize("pedido", ["build", "up", "inspect", "exec", "create", "export"])
def test_docker_con_error_limpia_y_falla(
    pedido: str, raiz: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    docker = DockerFalso(fallas={pedido: 125})
    comprobar_problemas(raiz, capsys, docker, f"falló {pedido}")
    if pedido == "build":
        assert "up" not in docker.pedidos()
    if pedido == "up":
        # Sin la aplicación, igual se revisa la imagen.
        assert "exec" not in docker.pedidos()
        assert "export" in docker.pedidos()

    # Una interrupción también muestra el registro y limpia.
    interrumpido = DockerFalso(fallas={pedido: KeyboardInterrupt()})
    with pytest.raises(KeyboardInterrupt):
        correr(raiz, interrumpido)
    assert "registro de la aplicación" in capsys.readouterr().out
    comprobar_limpieza(interrumpido)


def test_docker_ausente_rechazado(raiz: Path, capsys: pytest.CaptureFixture[str]) -> None:
    docker = DockerFalso(fallas={"version": 127})

    assert correr(raiz, docker) == 1

    assert "Docker no está disponible" in capsys.readouterr().err
    assert docker.pedidos() == ["version"]


def test_limpieza_fallida_rechazada(raiz: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for pedido in ("down", "rm"):
        docker = DockerFalso(fallas={pedido: 1})
        assert correr(raiz, docker) == 1
        assert f"falló {pedido}" in capsys.readouterr().err
        assert {"down", "rm"} <= set(docker.pedidos())


@pytest.mark.parametrize("error", [BrokenPipeError(), KeyboardInterrupt()])
def test_registro_fallido_limpia_igual(error: BaseException, raiz: Path) -> None:
    """Pasa si se cierra la salida o si alguien interrumpe por segunda vez."""
    docker = DockerFalso(fallas={"build": 1, "logs": error})

    with pytest.raises(type(error)):
        correr(raiz, docker)
    comprobar_limpieza(docker)


def test_problemas_informados_juntos(raiz: Path, capsys: pytest.CaptureFixture[str]) -> None:
    imagen = archivos_de_la_imagen() | {"app/.env": elemento(), "etc/nuevo": elemento()}
    del imagen["app/LICENSE"]
    docker = DockerFalso(imagen=imagen, sonda={"con_escritura": ["/tmp"]}, puertos={})

    comprobar_problemas(
        raiz,
        capsys,
        docker,
        "/app/.env",
        "/etc/nuevo",
        "/app/LICENSE",
        "/tmp",
        "{}",
        "/ respondió 503",
        cambios={"/": (503, b"")},
    )


def test_dockerfile_sin_base_rechazado(raiz: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (raiz / "Dockerfile").write_text("FROM node AS pantalla\n")
    comprobar_problemas(raiz, capsys, DockerFalso(), "AS base")


def test_ejecutar_comandos_reales(monkeypatch: pytest.MonkeyPatch) -> None:
    script = cargar_script()
    codigo = "import sys; print('sí'); print('no', file=sys.stderr); sys.exit(3)"

    assert script.ejecutar([sys.executable, "-c", codigo], 20) == (3, "sí\n", "no\n")

    ausente = script.ejecutar(["/inexistente/docker"], 20)
    assert ausente.codigo != 0
    assert "No se pudo iniciar" in ausente.error

    colgado = script.ejecutar([sys.executable, "-c", "import time; time.sleep(60)"], 1)
    assert colgado.codigo != 0
    assert "1 segundos" in colgado.error

    # La línea de comandos, sin Docker en el equipo.
    monkeypatch.setenv("PATH", "/inexistente")
    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(RAIZ / "scripts/probar_contenedor.py"), run_name="__main__")
    assert error.value.code == 1


def test_lectura_del_tar(tmp_path: Path) -> None:
    """Docker puede nombrar las rutas con o sin `./`, y un enlace duro conserva su destino."""
    duro = elemento(b"", type=tarfile.LNKTYPE, linkname="etc/a")
    escribir_tar(str(tmp_path / "a.tar"), {"./etc/a": elemento(b"1"), "etc/b": duro})

    entradas = cargar_script().leer_tar(tmp_path / "a.tar").entradas

    assert list(entradas) == ["etc/a", "etc/b"]
    assert entradas["etc/a"].huella == hashlib.sha256(b"1").hexdigest()
    assert entradas["etc/b"].enlace == "etc/a"
