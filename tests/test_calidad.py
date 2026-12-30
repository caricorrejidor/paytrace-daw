import json
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IMPORT_SIN_USAR = "import os\n"


def controlar_estilo(carpeta: Path) -> subprocess.CompletedProcess[str]:
    """Corre Ruff en una carpeta temporal con la configuración del proyecto."""
    shutil.copy(RAIZ / "pyproject.toml", carpeta)
    return subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--output-format=concise", "."],
        cwd=carpeta,
        capture_output=True,
        text=True,
        check=False,
    )


def test_estilo_invalido_rechazado(tmp_path: Path) -> None:
    (tmp_path / "modulo.py").write_text(IMPORT_SIN_USAR, encoding="utf-8")

    resultado = controlar_estilo(tmp_path)

    assert "F401" in resultado.stdout, resultado.stderr
    assert resultado.returncode == 1


def test_framework_excluido_del_estilo(tmp_path: Path) -> None:
    for carpeta in (".daw", ".claude", "app"):
        (tmp_path / carpeta).mkdir()
        (tmp_path / carpeta / "modulo.py").write_text(IMPORT_SIN_USAR, encoding="utf-8")

    resultado = controlar_estilo(tmp_path)

    rechazados = [
        linea.split(":")[0] for linea in resultado.stdout.splitlines() if "F401" in linea
    ]
    assert rechazados == ["app/modulo.py"], resultado.stderr
    assert resultado.returncode == 1


def test_comando_de_pantalla_faltante() -> None:
    paquete = json.loads((RAIZ / "frontend" / "package.json").read_text(encoding="utf-8"))
    scripts = paquete["scripts"]

    for nombre in ("lint", "typecheck"):
        assert nombre in scripts, f"Falta el script {nombre} en frontend/package.json"
    assert scripts["lint"].split() == ["oxlint", "--deny-warnings"]
    assert scripts["typecheck"] == "tsc"
