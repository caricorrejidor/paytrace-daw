"""Construye la imagen de PayTrace, la inicia y comprueba cómo funciona y qué contiene.

Necesita Docker y el puerto 8000 libre. Solo usa la biblioteca estándar. Borra los contenedores y la
red que crea, y conserva la imagen `paytrace:local`.
"""

import hashlib
import json
import re
import subprocess
import sys
import tarfile
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.client import HTTPConnection, HTTPException
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import NamedTuple

RAIZ = Path(__file__).resolve().parent.parent
IMAGEN = "paytrace:local"
PROYECTO = "paytrace-control"
CONTENEDOR = f"{PROYECTO}-paytrace-1"
# Contenedores que nunca se inician: solo sirven para exportar el contenido de cada imagen.
COPIAS = [f"{PROYECTO}-imagen", f"{PROYECTO}-base"]
PUERTO = 8000
PUERTOS_ESPERADOS = {f"{PUERTO}/tcp": [{"HostIp": "127.0.0.1", "HostPort": str(PUERTO)}]}
USUARIO = "10001"
CAPACIDADES = ["CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb"]
# De los 10 minutos del CI, quedan más de 3 para comprobar, mostrar el registro y limpiar.
LIMITE_CONSTRUCCION = 300
LIMITE_INICIO = 90
LIMITE = 60

OPERACIONES = ["OP-0001", "OP-0002", "OP-0003", "OP-0004", "OP-0005"]
DIAGNOSTICO = {
    "diagnostico": {
        "causa": "fondos insuficientes",
        "eventos_citados": ["EV-0102"],
        "recomendacion": "Avisar al cliente que no tenía saldo. No se debitó nada",
        "evidencia_recomendacion": [],
    },
    "aviso": None,
}

PAQUETES = "app/.venv/lib/python3.12/site-packages"
LICENCIA_PYTHON = "usr/local/lib/python3.12/LICENSE.txt"
ATRIBUCIONES = "app/THIRD_PARTY_NOTICES.md"
LICENCIAS = [
    "app/LICENSE",
    ATRIBUCIONES,
    "app/licenses/ibm-plex/LICENSE-ibm-plex-mono.txt",
    "app/licenses/ibm-plex/LICENSE-ibm-plex-sans.txt",
    "app/licenses/react-dom/LICENSE",
    "app/licenses/react/LICENSE",
    "app/licenses/rolldown/LICENSE",
    "app/licenses/rolldown/THIRD-PARTY-LICENSE",
    "app/licenses/scheduler/LICENSE",
    "app/licenses/vite/LICENSE.md",
]
# Nombres exactos: un archivo nuevo en app/ se agrega acá después de revisarlo. Un patrón como
# app/*.py dejaría pasar un test o una copia olvidada.
ARCHIVOS = [
    *LICENCIAS,
    *(f"app/app/{modulo}.py" for modulo in ("almacenamiento", "bandeja", "diagnostico", "dominio")),
    "app/app/main.py",
    "app/app/datos/operaciones.json",
    "app/frontend/dist/index.html",
    *(f"app/.venv/{nombre}" for nombre in (".gitignore", ".lock", "CACHEDIR.TAG", "pyvenv.cfg")),
    *(f"app/.venv/bin/activate{fin}" for fin in ("", ".bat", ".csh", ".fish", ".nu", ".ps1")),
    "app/.venv/bin/activate.xsh",
    "app/.venv/bin/activate_this.py",
    "app/.venv/bin/deactivate.bat",
    "app/.venv/bin/pydoc.bat",
]
# Vite agrega al nombre ocho caracteres que dependen del contenido.
COMPILADOS = re.compile(
    r"app/frontend/dist/assets/"
    r"(index-[\w-]{8}\.(js|css)|ibm-plex-(mono|sans)-latin-[456]00-normal-[\w-]{8}\.woff2)"
)
ENLACES = {
    "app/.venv/lib64": "lib",
    "app/.venv/bin/python": "/usr/local/bin/python3",
    "app/.venv/bin/python3": "python",
    "app/.venv/bin/python3.12": "python",
}

# Corre dentro del contenedor. Informa los datos de cada proceso, las carpetas donde pudo escribir y
# las que puede atravesar pero no listar. Recibe la raíz para que los tests usen otra.
SONDA = """
import json, os, sys, tempfile

raiz = sys.argv[1]
procesos = {}
for pid in filter(str.isdigit, os.listdir(os.path.join(raiz, "proc"))):
    try:
        with open(os.path.join(raiz, "proc", pid, "status"), encoding="utf-8") as archivo:
            campos = [linea.partition(":") for linea in archivo]
    except (FileNotFoundError, ProcessLookupError):
        continue  # Terminó mientras se leía.
    procesos[pid] = {campo: valor.split() for campo, _, valor in campos}

con_escritura, sin_revisar = [], []

def anotar(error):
    if os.access(error.filename, os.X_OK):
        sin_revisar.append(error.filename)

for carpeta, hijas, _ in os.walk(raiz, onerror=anotar):
    hijas.sort()
    if carpeta == raiz:
        hijas[:] = [hija for hija in hijas if hija not in ("proc", "sys")]
    try:
        with tempfile.NamedTemporaryFile(dir=carpeta):
            con_escritura.append(carpeta)
    except OSError:
        pass

print(json.dumps(
    {"procesos": procesos, "con_escritura": con_escritura, "sin_revisar": sin_revisar}
))
"""


class Resultado(NamedTuple):
    codigo: int
    salida: str
    error: str


class Entrada(NamedTuple):
    """Lo que se compara de cada archivo. La fecha no: cambia en cada construcción."""

    tipo: bytes
    modo: int
    dueno: int
    grupo: int
    enlace: str
    tamano: int
    huella: str
    # El privilegio que un programa puede tener por sí mismo, aparte de sus permisos.
    capacidad: str | None


class Contenido(NamedTuple):
    entradas: dict[str, Entrada]
    textos: dict[str, str]


Ejecutor = Callable[[list[str], int], Resultado]
Pedir = Callable[[str], tuple[int, bytes]]


class ErrorDePrueba(Exception):
    """Algo impidió hacer una comprobación."""


def ejecutar(comando: list[str], limite: int) -> Resultado:
    """Corre un comando, sin shell, y lo corta al llegar al límite de segundos."""
    try:
        proceso = subprocess.run(
            comando,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=limite,
            check=False,
        )
    except OSError as error:
        return Resultado(127, "", f"No se pudo iniciar: {error}")
    except subprocess.TimeoutExpired:
        return Resultado(1, "", f"Se cortó a los {limite} segundos.")
    return Resultado(proceso.returncode, proceso.stdout, proceso.stderr)


def pedir(ruta: str, puerto: int = PUERTO) -> tuple[int, bytes]:
    """Pide una ruta a la aplicación. http.client ignora los proxies configurados en el equipo."""
    conexion = HTTPConnection("127.0.0.1", puerto, timeout=10)
    try:
        conexion.request("GET", ruta)
        respuesta = conexion.getresponse()
        return respuesta.status, respuesta.read()
    finally:
        conexion.close()


class Docker:
    """Los comandos de Docker de la prueba, siempre sobre su propio proyecto."""

    def __init__(self, raiz: Path, ejecutor: Ejecutor) -> None:
        self.ejecutor = ejecutor
        # Con --file, Compose no suma compose.override.yaml ni lo que indique COMPOSE_FILE.
        archivo = str(raiz / "compose.yaml")
        self.compose = ["compose", "--project-name", PROYECTO, "--file", archivo]

    def correr(self, comando: list[str], limite: int = LIMITE) -> str:
        """Devuelve la salida del comando, o lanza ErrorDePrueba si falla."""
        resultado = self.ejecutor(["docker", *comando], limite)
        if resultado.codigo != 0:
            nombre = comando[len(self.compose)] if comando[0] == "compose" else comando[0]
            salida = f"{resultado.error}\n{resultado.salida}".strip()
            raise ErrorDePrueba(f"docker {nombre} terminó con {resultado.codigo}: {salida}")
        return resultado.salida

    def probar(self, comando: list[str], limite: int = LIMITE) -> list[str]:
        """Corre un comando del que solo importa si falla."""
        try:
            self.correr(comando, limite)
        except ErrorDePrueba as error:
            return [str(error)]
        return []

    def mostrar_registro(self) -> None:
        comando = ["docker", *self.compose, "logs", "--no-color"]
        _, salida, error = self.ejecutor(comando, LIMITE)
        print(f"===== Registro de la aplicación =====\n{salida}{error}", flush=True)

    def limpiar(self) -> list[str]:
        """Borra solo lo que crea esta prueba, aunque uno de los dos comandos falle."""
        baja = [*self.compose, "down", "--volumes", "--remove-orphans"]
        return self.probar(baja) + self.probar(["rm", "--force", *COPIAS])


def intentar(comprobacion: Callable[[], list[str]]) -> list[str]:
    """Los problemas de una comprobación. Si no se pudo hacer, eso también es un problema."""
    try:
        return comprobacion()
    except (ErrorDePrueba, OSError, HTTPException, tarfile.TarError, ValueError) as error:
        return [str(error) or type(error).__name__]


def leer_json(cuerpo: bytes) -> object:
    try:
        return json.loads(cuerpo)
    except ValueError:
        return None


def problemas_de_la_pagina(pedir: Pedir) -> list[str]:
    """Pide la página y cada archivo que nombra, también las tipografías de los estilos."""
    estado, pagina = pedir("/")
    if estado != 200:
        return [f"/ respondió {estado}"]
    pendientes = re.findall(r"/assets/[\w.-]+", pagina.decode("utf-8", "replace"))
    problemas = []
    extensiones = {ruta.rpartition(".")[2] for ruta in pendientes}
    if b'<div id="root">' not in pagina or not {"js", "css"} <= extensiones:
        problemas.append("La página no es la de PayTrace, o no carga su código y sus estilos")
    for ruta in pendientes:
        estado, cuerpo = pedir(ruta)
        if estado != 200:
            problemas.append(f"{ruta} respondió {estado}")
        elif not cuerpo:
            problemas.append(f"{ruta} está vacío")
        elif ruta.endswith(".css"):
            nombradas = re.findall(r"/assets/[\w.-]+", cuerpo.decode("utf-8", "replace"))
            # Cada una se pide una sola vez, aunque los estilos se citen entre sí.
            pendientes += [nueva for nueva in dict.fromkeys(nombradas) if nueva not in pendientes]
    return problemas


def problemas_de_la_api(pedir: Pedir) -> list[str]:
    """Pide las cinco operaciones y el diagnóstico completo de OP-0001."""
    problemas = []
    estado, cuerpo = pedir("/api/operaciones")
    datos = leer_json(cuerpo)
    lista = datos if isinstance(datos, list) else []
    if estado != 200:
        problemas.append(f"/api/operaciones respondió {estado}")
    elif [fila.get("id") if isinstance(fila, dict) else fila for fila in lista] != OPERACIONES:
        problemas.append("La lista no tiene las cinco operaciones simuladas")

    estado, cuerpo = pedir("/api/diagnostico?id=OP-0001")
    if estado != 200:
        problemas.append(f"/api/diagnostico?id=OP-0001 respondió {estado}")
    elif leer_json(cuerpo) != DIAGNOSTICO:
        problemas.append("El diagnóstico de OP-0001 no es el esperado")
    return problemas


def problemas_del_puerto(docker: Docker) -> list[str]:
    formato = "{{json .NetworkSettings.Ports}}"
    puertos = json.loads(docker.correr(["inspect", "--format", formato, CONTENEDOR]))
    if puertos == PUERTOS_ESPERADOS:
        return []
    return [f"El único puerto abierto debe ser 127.0.0.1:{PUERTO}: {json.dumps(puertos)}"]


def evaluar_sonda(
    procesos: dict[str, dict[str, list[str]]], con_escritura: list[str], sin_revisar: list[str]
) -> list[str]:
    """Busca procesos con privilegios y carpetas con escritura en lo que informó la sonda."""
    problemas = [] if "1" in procesos else ["La sonda no vio el proceso principal"]
    for pid, datos in procesos.items():
        proceso = f"El proceso {pid} ({' '.join(datos['Name'])})"
        identidades = {*datos["Uid"], *datos["Gid"], *datos["Groups"]}
        if identidades != {USUARIO}:
            problemas.append(f"{proceso} corre con {sorted(identidades)} y no con {USUARIO}")
        capacidades = [campo for campo in CAPACIDADES if int(datos[campo][0], 16) != 0]
        if capacidades:
            problemas.append(f"{proceso} tiene capacidades: {', '.join(capacidades)}")
        if datos["NoNewPrivs"] != ["1"]:
            problemas.append(f"{proceso} puede obtener privilegios nuevos")
    problemas += [f"Carpeta con escritura: {carpeta}" for carpeta in con_escritura]
    return problemas + [f"Carpeta que no se pudo revisar: {carpeta}" for carpeta in sin_revisar]


def problemas_de_privilegios(docker: Docker) -> list[str]:
    salida = docker.correr(["exec", CONTENEDOR, "python", "-I", "-c", SONDA, "/"])
    return evaluar_sonda(**json.loads(salida))


def leer_tar(ruta: Path) -> Contenido:
    """Lee las entradas exportadas, y el texto de las atribuciones y de las listas de paquetes."""
    contenido = Contenido({}, {})
    with tarfile.open(ruta) as tar:
        for info in tar:
            nombre = info.name.removeprefix("./")
            # Solo los archivos comunes: un enlace puede nombrar algo que no está.
            archivo = tar.extractfile(info) if info.isreg() else None
            datos = archivo.read() if archivo else b""
            contenido.entradas[nombre] = Entrada(
                info.type,
                info.mode,
                info.uid,
                info.gid,
                info.linkname,
                info.size,
                hashlib.sha256(datos).hexdigest(),
                info.pax_headers.get("SCHILY.xattr.security.capability"),
            )
            if nombre == ATRIBUCIONES or re.fullmatch(rf"{PAQUETES}/[^/]+/RECORD", nombre):
                contenido.textos[nombre] = datos.decode("utf-8")
    return contenido


def es_de_la_aplicacion(ruta: str) -> bool:
    return ruta == "app" or ruta.startswith("app/")


def problemas_del_sistema(imagen: dict[str, Entrada], base: dict[str, Entrada]) -> list[str]:
    """Fuera de /app, la imagen debe ser idéntica a su base."""
    problemas = []
    for ruta in sorted(imagen.keys() | base.keys()):
        if es_de_la_aplicacion(ruta) or imagen.get(ruta) == base.get(ruta):
            continue
        cambio = "cambiado" if ruta in base else "agregado"
        if ruta not in imagen:
            cambio = "borrado"
        problemas.append(f"Archivo del sistema {cambio}: /{ruta}")
    return problemas


def archivos_de_los_paquetes(contenido: Contenido) -> set[str]:
    """Lo que cada paquete declara en su RECORD, y lo que Python compila a partir de eso.

    Un paquete puede traer archivos con nombre de test, así que se compara con esa lista.
    """
    declarados = set()
    for ruta, texto in contenido.textos.items():
        if ruta.endswith("/RECORD"):
            for linea in texto.splitlines():
                declarado = linea.rsplit(",", 2)[0]
                # Los comandos se declaran relativos a la carpeta de paquetes.
                comando = declarado.removeprefix("../../../bin/")
                carpeta = PAQUETES if comando == declarado else "app/.venv/bin"
                declarados.add(f"{carpeta}/{comando}")
    compilados = {
        ruta
        for ruta in contenido.entradas
        if (partes := re.fullmatch(r"(.+/)__pycache__/([^/]+)\.cpython-312\.pyc", ruta))
        and f"{partes[1]}{partes[2]}.py" in declarados
    }
    return declarados | compilados


def carpetas_de(rutas: Iterable[str]) -> set[str]:
    return {carpeta.as_posix() for ruta in rutas for carpeta in PurePosixPath(ruta).parents}


def problemas_de_la_aplicacion(contenido: Contenido) -> list[str]:
    """Dentro de /app, solo puede estar lo permitido, del administrador y sin escritura."""
    archivos = {*ARCHIVOS, *archivos_de_los_paquetes(contenido)}
    archivos |= {ruta for ruta in contenido.entradas if COMPILADOS.fullmatch(ruta)}
    carpetas = carpetas_de([*archivos, f"{PAQUETES}/*"])
    problemas = []
    for ruta, entrada in contenido.entradas.items():
        if not es_de_la_aplicacion(ruta):
            continue
        permitida = {
            tarfile.REGTYPE: ruta in archivos,
            tarfile.DIRTYPE: ruta in carpetas,
            tarfile.SYMTYPE: ENLACES.get(ruta) == entrada.enlace,
        }
        if not permitida.get(entrada.tipo, False):
            problemas.append(f"No permitido en la imagen: /{ruta}")
        # Los permisos de un enlace no cuentan: valen los de su destino.
        con_escritura = entrada.tipo != tarfile.SYMTYPE and entrada.modo & 0o022
        if entrada.dueno != 0 or entrada.grupo != 0 or con_escritura:
            problemas.append(f"Permite cambios: /{ruta}")
    return problemas


def problemas_de_licencias(contenido: Contenido) -> list[str]:
    """Cada componente debe tener su texto, y cada paquete, su fila en las atribuciones."""
    con_texto = {ruta for ruta, entrada in contenido.entradas.items() if entrada.tamano > 0}
    problemas = [
        f"Falta la licencia: /{ruta}"
        for ruta in [*LICENCIAS, LICENCIA_PYTHON]
        if ruta not in con_texto
    ]
    atribuciones = contenido.textos.get(ATRIBUCIONES, "")
    atribuidos = re.findall(r"^\| `([^`]+)` \|", atribuciones, re.MULTILINE)
    paquetes = {
        encontrado[1]
        for ruta in contenido.entradas
        if (encontrado := re.match(rf"{PAQUETES}/([^/]+)\.dist-info(/|$)", ruta))
    }
    if not paquetes:
        problemas.append(f"No hay paquetes en /{PAQUETES}")
    for paquete in sorted(paquetes):
        licencia = re.compile(rf"{PAQUETES}/{re.escape(paquete)}\.dist-info/(.+/)?LICENSE[^/]*")
        if not any(licencia.fullmatch(ruta) for ruta in con_texto):
            problemas.append(f"Falta la licencia: {paquete}")
        nombre = re.sub(r"[-_.]+", "-", paquete.rpartition("-")[0]).lower()
        if nombre not in atribuidos:
            problemas.append(f"Falta en las atribuciones: {nombre}")
    return problemas


def leer_base(dockerfile: str) -> str:
    """La imagen de la que parte la final, para no repetir su versión en este archivo."""
    base = re.search(r"^FROM (\S+) AS base$", dockerfile, re.MULTILINE)
    if not base:
        raise ErrorDePrueba("El Dockerfile no tiene una etapa `AS base`")
    return base[1]


def problemas_del_contenido(docker: Docker, raiz: Path) -> list[str]:
    """Exporta la imagen y su base, y las compara."""
    base = leer_base((raiz / "Dockerfile").read_text(encoding="utf-8"))

    with TemporaryDirectory() as temporal, ThreadPoolExecutor() as hilos:

        def exportar(copia: str, imagen: str) -> Contenido:
            destino = Path(temporal, f"{copia}.tar")
            docker.correr(["create", "--name", copia, imagen])
            docker.correr(["export", "--output", str(destino), copia])
            return leer_tar(destino)

        contenido, contenido_base = hilos.map(exportar, COPIAS, [IMAGEN, base])
    return [
        *problemas_del_sistema(contenido.entradas, contenido_base.entradas),
        *problemas_de_la_aplicacion(contenido),
        *problemas_de_licencias(contenido),
    ]


def reunir_problemas(docker: Docker, raiz: Path, pedir: Pedir) -> list[str]:
    """Construye, inicia y hace todas las comprobaciones, aunque una encuentre problemas."""
    print("Construyendo la imagen...", flush=True)
    problemas = docker.probar([*docker.compose, "build"], LIMITE_CONSTRUCCION)
    if problemas:
        return problemas

    print("Iniciando y comprobando el contenedor...", flush=True)
    inicio = ["up", "--no-build", "--force-recreate", "--detach"]
    espera = ["--wait", "--wait-timeout", "60"]
    problemas = docker.probar([*docker.compose, *inicio, *espera], LIMITE_INICIO)
    comprobaciones = [partial(problemas_del_contenido, docker, raiz)]
    if not problemas:
        comprobaciones += [
            partial(problemas_de_la_pagina, pedir),
            partial(problemas_de_la_api, pedir),
            partial(problemas_del_puerto, docker),
            partial(problemas_de_privilegios, docker),
        ]
    with ThreadPoolExecutor() as hilos:
        for encontrados in hilos.map(intentar, comprobaciones):
            problemas += encontrados
    return problemas


def main(raiz: Path = RAIZ, ejecutor: Ejecutor = ejecutar, pedir: Pedir = pedir) -> int:
    docker = Docker(raiz, ejecutor)
    ausente = docker.probar(["version"])
    if ausente:
        print(f"Docker no está disponible. {ausente[0]}", file=sys.stderr)
        return 1

    # Lo que haya dejado una corrida anterior interrumpida.
    docker.limpiar()
    problemas: list[str] = []
    completa = False
    try:
        problemas = reunir_problemas(docker, raiz, pedir)
        completa = True
    finally:
        try:
            if problemas or not completa:
                docker.mostrar_registro()
        finally:
            problemas += docker.limpiar()
        for problema in problemas:
            print(f"- {problema}", file=sys.stderr)
    if problemas:
        return 1
    print("El contenedor cumple todas las comprobaciones.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
