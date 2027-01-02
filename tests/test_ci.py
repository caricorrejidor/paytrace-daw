import difflib
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml"
CABECERA = """\
name: CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.event.pull_request.number || github.sha }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
"""
# SHA reemplaza a los 40 caracteres de cada acción, para poder actualizarlas sin tocar el test.
CHECKOUT = """\
      - uses: actions/checkout@SHA
        with:
          persist-credentials: false
"""
UV = """\
      - uses: astral-sh/setup-uv@SHA
        with:
          version: 0.13.6
          enable-cache: false
"""
NODE = """\
      - uses: actions/setup-node@SHA
        with:
          node-version: 22.23.4
          package-manager-cache: false
"""
INSTALAR_SERVIDOR = "uv sync --locked"
INSTALAR_PANTALLA = "npm ci --ignore-scripts"
CHECKS = {
    "tests-servidor": (
        "Tests y cobertura del servidor",
        UV,
        [INSTALAR_SERVIDOR, "uv run --locked python scripts/pruebas.py --parte servidor"],
    ),
    "tests-pantalla": ("Tests y cobertura de la pantalla", NODE, [INSTALAR_PANTALLA, "npm test"]),
    "estilo": (
        "Estilo",
        UV + NODE,
        [INSTALAR_SERVIDOR, "uv run --locked ruff check .", INSTALAR_PANTALLA, "npm run lint"],
    ),
    "tipos": ("Tipos", NODE, [INSTALAR_PANTALLA, "npm run typecheck"]),
    "compilacion": ("Compilación", NODE, [INSTALAR_PANTALLA, "npm run build"]),
    "contenedor": ("Contenedor", "", ["python3 scripts/probar_contenedor.py"]),
}


def leer_workflow() -> str:
    assert WORKFLOW.is_file(), "Falta .github/workflows/ci.yml"
    return WORKFLOW.read_text(encoding="utf-8")


def alterar(texto: str, original: str, reemplazo: str) -> str:
    """Cambia la primera aparición y falla si no existe: una copia igual no prueba nada."""
    assert original in texto, f"El workflow no contiene {original!r}"
    return texto.replace(original, reemplazo, 1)


def job_esperado(job: str) -> str:
    nombre, herramientas, comandos = CHECKS[job]
    pasos = "".join(
        f"      - run: {comando}\n"
        + ("        working-directory: frontend\n" if comando.startswith("npm ") else "")
        for comando in comandos
    )
    return (
        f"  {job}:\n    name: {nombre}\n    runs-on: ubuntu-24.04\n    timeout-minutes: 10\n"
        f"    steps:\n{CHECKOUT}{herramientas}{pasos}"
    )


def buscar_problemas(workflow: str) -> list[str]:
    """Compara el workflow completo con el esperado, sin comentarios ni líneas vacías.

    Una lista de cambios prohibidos dejaría pasar los que nadie previó, como `shell: echo {0}`.
    """
    texto = re.sub(r"[ \t]*(?:(?<=\s)|^)#.*$", "", workflow, flags=re.MULTILINE)
    texto = re.sub(r"(uses: \S+@)[0-9a-f]{40}$", r"\1SHA", texto, flags=re.MULTILINE)
    lineas = [linea for linea in texto.splitlines() if linea.strip()]
    esperado = (CABECERA + "".join(job_esperado(job) for job in CHECKS)).splitlines()
    diferencias = difflib.unified_diff(esperado, lineas, "esperado", "workflow", lineterm="", n=0)
    return list(diferencias)


def comprobar_rechazo(original: str, reemplazo: str) -> None:
    """El workflow real es el esperado y la copia alterada no."""
    workflow = leer_workflow()
    assert buscar_problemas(workflow) == []
    assert buscar_problemas(alterar(workflow, original, reemplazo)) != []


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        *((f"    name: {nombre}\n", f"    name: {nombre} 2\n") for nombre, _, _ in CHECKS.values()),
        *((f"run: {comandos[-1]}\n", "run: echo ok\n") for _, _, comandos in CHECKS.values()),
        ("run: npm test\n", "run: npm test || true\n"),
        # YAML une las dos líneas en `npm test || true`.
        ("run: npm test\n", "run: npm test\n          || true\n"),
        ("run: npm test\n", "run: npm test\n        shell: echo {0}\n"),
        ("run: npm test\n        working-directory: frontend\n", "run: npm test\n"),
        ("    name: Tipos\n", "    name: Tipos\n    continue-on-error: true\n"),
        ("    name: Tipos\n", '    name: Tipos\n    "if": false\n'),
        ("    name: Tipos\n    runs-on: ubuntu-24.04\n", "    name: Tipos\n    runs-on: propio\n"),
        ("  tipos:\n", "  otro:\n"),
        ("persist-credentials: false\n", "persist-credentials: false\n          ref: main\n"),
        ("jobs:\n", "defaults:\n  run:\n    shell: echo {0}\njobs:\n"),
        ("  pull_request:\n", ""),
        ("  pull_request:\n", "  pull_request_target:\n"),
        ("    branches: [main]\n", "    branches: [otra]\n"),
        ("${{ github.event_name == 'pull_request' }}", "true"),
        (" || github.sha", " || github.ref"),
    ],
)
def test_checks_con_nombre_fijo(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize("accion", ["actions/checkout", "actions/setup-node", "astral-sh/setup-uv"])
@pytest.mark.parametrize("version", ["v7", "main", "3d3c42e"])
def test_accion_sin_version_fija_rechazada(accion: str, version: str) -> None:
    fijada = re.search(rf"{accion}@\S+", leer_workflow())
    assert fijada, f"El workflow no usa {accion}"

    comprobar_rechazo(fijada.group(), f"{accion}@{version}")


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("  contents: read\n", "  contents: write\n"),
        ("  contents: read\n", "  contents: read\n  packages: write\n"),
        ("permissions:\n  contents: read\n", ""),
        ("    name: Tipos\n", '    name: Tipos\n    "permissions": write-all\n'),
        ("    name: Tipos\n", "    name: Tipos\n    env:\n      CLAVE: ${{ secrets.CLAVE }}\n"),
        ("persist-credentials: false", "persist-credentials: true"),
    ],
)
def test_permiso_o_secreto_no_autorizado(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize("job", CHECKS)
@pytest.mark.parametrize("limite", ["", "    timeout-minutes: 11\n"])
def test_limite_de_tiempo_faltante(job: str, limite: str) -> None:
    inicio = f"    name: {CHECKS[job][0]}\n    runs-on: ubuntu-24.04\n"

    comprobar_rechazo(f"{inicio}    timeout-minutes: 10\n", f"{inicio}{limite}")


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("run: uv sync --locked\n", "run: uv sync\n"),
        ("run: uv run --locked ruff", "run: uv run ruff"),
        ("run: npm ci --ignore-scripts\n", "run: npm install\n"),
        ("run: npm ci --ignore-scripts\n", 'run: npm ci --ignore-scripts\n      - "run": npm i\n'),
        ("enable-cache: false", "enable-cache: true"),
        ("package-manager-cache: false", "cache: npm"),
    ],
)
def test_instalacion_sin_lockfile_rechazada(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


def test_lockfile_invalido_rechazado(tmp_path: Path) -> None:
    assert f"run: {INSTALAR_SERVIDOR}\n" in leer_workflow()
    proyecto = tmp_path / "proyecto"
    proyecto.mkdir()
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("UV_")} | {
        "UV_CACHE_DIR": str(tmp_path / "cache"),
        "UV_OFFLINE": "1",
        "UV_PYTHON": sys.executable,
    }

    def declarar_python(requisito: str) -> None:
        (proyecto / "pyproject.toml").write_text(
            f'[project]\nname = "temporal"\nversion = "0"\nrequires-python = "{requisito}"\n',
            encoding="utf-8",
        )

    def correr(comando: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            comando, cwd=proyecto, env=entorno, capture_output=True, text=True, check=False
        )

    declarar_python(">=3.12")
    bloqueo = correr(["uv", "lock"])
    assert bloqueo.returncode == 0, bloqueo.stderr
    correcto = correr(INSTALAR_SERVIDOR.split())
    assert correcto.returncode == 0, correcto.stderr

    declarar_python(">=3.12,<3.13")
    invalido = correr(INSTALAR_SERVIDOR.split())
    assert invalido.returncode != 0
    assert "needs to be updated" in invalido.stderr
