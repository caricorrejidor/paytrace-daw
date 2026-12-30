import re
from pathlib import Path

import pytest


def normalizar_lcov(texto: str) -> str:
    """Convierte cada `FN:inicio,fin,nombre` en `FN:inicio,nombre` y deja igual el resto."""
    return re.sub(r"^FN:(\d+),\d+,", r"FN:\1,", texto, flags=re.MULTILINE)


def pytest_unconfigure(config: pytest.Config) -> None:
    # DAW no lee la línea final que agrega coverage.py 7 y contaría cada función dos veces.
    # Se puede quitar cuando lea ese formato.
    informes = getattr(config.option, "cov_report", {})
    if "lcov" not in informes:
        return
    ruta = Path(informes["lcov"] or "coverage.lcov")
    if ruta.is_file():
        ruta.write_text(normalizar_lcov(ruta.read_text(encoding="utf-8")), encoding="utf-8")
