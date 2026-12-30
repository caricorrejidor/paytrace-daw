import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
ATRIBUCIONES = RAIZ / "THIRD_PARTY_NOTICES.md"

# SHA-256 de los originales de DAW, commit fdf8fcb931d1de0ad8b61b816af225f90489856a.
TEXTOS_DE_DAW = {
    "licenses/daw/LICENSE": "60edf606ab95aff23c71dcd00acba03ad7ea9775c05fda1a133cd03743992662",
    "licenses/daw/NOTICE": "b8441d551cd1610eb85c878ad900334f2a00018bb8a039daa6f0828a98117a9e",
}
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
