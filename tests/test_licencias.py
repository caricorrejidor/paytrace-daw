import hashlib
import json
import os
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
ATRIBUCIONES = RAIZ / "THIRD_PARTY_NOTICES.md"

# SHA-256 de los originales de DAW, commit fdf8fcb931d1de0ad8b61b816af225f90489856a.
TEXTOS_DE_DAW = {
    "licenses/daw/LICENSE": "60edf606ab95aff23c71dcd00acba03ad7ea9775c05fda1a133cd03743992662",
    "licenses/daw/NOTICE": "b8441d551cd1610eb85c878ad900334f2a00018bb8a039daa6f0828a98117a9e",
}
# SHA-256 del texto MIT original, con "Copyright (c) 2026 Carina Correjidor" como titular.
LICENCIA_PROPIA = "be4fd3bc2b8eaeb7cf948ed81cfe197b10bb24b51ee440a7f02728819745fe37"
CAMPOS = ["Titular", "Versión", "Origen", "Licencia", "Ubicación", "Texto de licencia"]
AGENTES_ADAPTADOS = [
    "daw-arch-auditor.md",
    "daw-impact-scanner.md",
    "daw-implementer.md",
    "daw-module-verifier.md",
    "daw-sec-auditor.md",
]


def leer_componente(nombre: str) -> dict[str, str]:
    """Devuelve la tabla de datos de un componente del documento de atribuciones."""
    texto = ATRIBUCIONES.read_text(encoding="utf-8")
    seccion = texto.split(f"\n## {nombre}\n", 1)[1].split("\n## ", 1)[0]
    return dict(re.findall(r"^\| ([^|]+?) \| (.+?) \|$", seccion, re.MULTILINE))


def dependencias_del_servidor() -> set[str]:
    """Recorre uv.lock desde PayTrace, sin las herramientas de desarrollo."""
    bloqueo = tomllib.loads((RAIZ / "uv.lock").read_text(encoding="utf-8"))
    paquetes = {paquete["name"]: paquete for paquete in bloqueo["package"]}
    encontradas: set[str] = set()
    pendientes = ["paytrace"]
    while pendientes:
        for dependencia in paquetes[pendientes.pop()].get("dependencies", []):
            nombre = dependencia["name"]
            assert "extra" not in dependencia, f"{nombre} suma paquetes que no se recorren"
            # La imagen es de Linux.
            solo_windows = dependencia.get("marker") == "sys_platform == 'win32'"
            if nombre not in encontradas and not solo_windows:
                encontradas.add(nombre)
                pendientes.append(nombre)
    return encontradas


def componentes_de_la_pantalla() -> set[str]:
    """Las dependencias de ejecución, y las herramientas que dejan código en la compilación."""
    texto = (RAIZ / "frontend" / "package-lock.json").read_text(encoding="utf-8")
    ejecucion = {
        ruta.rpartition("node_modules/")[2]
        for ruta, paquete in json.loads(texto)["packages"].items()
        if ruta and not paquete.get("dev")
    }
    return ejecucion | {"vite", "rolldown"}


def buscar_sin_atribucion(atribuciones: str, componentes: set[str]) -> list[str]:
    """Devuelve los componentes que no encabezan una fila de las tablas."""
    atribuidos = re.findall(r"^\| `([^`]+)` \|", atribuciones, re.MULTILINE)
    return sorted(componentes - set(atribuidos))


def esta_ignorado(carpeta: Path, ruta: str) -> bool:
    """Consulta el .gitignore del proyecto en un repositorio temporal y aislado."""
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "init", "--quiet", carpeta], env=entorno, check=True)
    shutil.copy(RAIZ / ".gitignore", carpeta)
    resultado = subprocess.run(
        ["git", "-c", "core.excludesFile=/dev/null", "check-ignore", "--quiet", ruta],
        cwd=carpeta,
        env=entorno,
        check=False,
    )
    assert resultado.returncode in (0, 1), "git no pudo evaluar el .gitignore"
    return resultado.returncode == 0


@pytest.mark.parametrize(("ruta", "sha256"), TEXTOS_DE_DAW.items())
def test_texto_legal_faltante_o_alterado(ruta: str, sha256: str) -> None:
    archivo = RAIZ / ruta
    assert archivo.is_file(), f"Falta {ruta}"
    assert hashlib.sha256(archivo.read_bytes()).hexdigest() == sha256, f"{ruta} fue alterado"


def test_licencia_propia_faltante_o_alterada() -> None:
    licencia = RAIZ / "LICENSE"
    assert licencia.is_file(), "Falta LICENSE"
    texto = licencia.read_bytes()
    assert hashlib.sha256(texto).hexdigest() == LICENCIA_PROPIA, "LICENSE fue alterado"
    assert b"Copyright (c) 2026 Carina Correjidor\n" in texto


def test_componente_de_la_imagen_faltante_en_atribuciones() -> None:
    servidor, pantalla = dependencias_del_servidor(), componentes_de_la_pantalla()
    assert {"fastapi", "uvicorn", "pydantic-core"} <= servidor
    assert {"react", "react-dom", "scheduler"} <= pantalla
    assert not {"pytest", "colorama", "vitest"} & (servidor | pantalla)

    atribuciones = ATRIBUCIONES.read_text(encoding="utf-8")
    componentes = servidor | pantalla
    assert buscar_sin_atribucion(atribuciones, componentes) == []
    for componente in componentes:
        sin_fila = atribuciones.replace(f"| `{componente}` |", "| |")
        assert buscar_sin_atribucion(sin_fila, componentes) == [componente]


@pytest.mark.parametrize("componente", ["DAW", "IBM Plex"])
def test_atribuciones_completas(componente: str) -> None:
    datos = leer_componente(componente)
    assert [campo for campo in CAMPOS if not datos.get(campo, "").strip()] == []


@pytest.mark.parametrize("componente", ["DAW", "IBM Plex"])
def test_ruta_faltante_en_atribuciones(componente: str) -> None:
    datos = leer_componente(componente)
    for campo in ["Ubicación", "Texto de licencia"]:
        rutas = re.findall(r"`([^`]+)`", datos[campo])
        assert rutas, f"{componente}: {campo} no cita rutas"
        assert [ruta for ruta in rutas if not (RAIZ / ruta).exists()] == []


def test_agentes_adaptados() -> None:
    texto = ATRIBUCIONES.read_text(encoding="utf-8")
    assert [agente for agente in AGENTES_ADAPTADOS if agente not in texto] == []


@pytest.mark.parametrize("carpeta", ["", "frontend/", "a/b/"])
@pytest.mark.parametrize("nombre", [".env", ".env.local", "clave.pem", "clave.key"])
def test_secretos_ignorados(tmp_path: Path, carpeta: str, nombre: str) -> None:
    assert esta_ignorado(tmp_path, carpeta + nombre)


@pytest.mark.parametrize("carpeta", ["", "frontend/", "a/b/"])
def test_env_example_versionable(tmp_path: Path, carpeta: str) -> None:
    assert not esta_ignorado(tmp_path, carpeta + ".env.example")
