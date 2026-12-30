"""Corre las pruebas del servidor y de la pantalla, y une su cobertura."""

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

RAIZ = Path(__file__).resolve().parent.parent
VITEST = "frontend/node_modules/.bin/vitest"
INSTALAR_PANTALLA = "npm --prefix frontend ci --ignore-scripts"
TESTS_PANTALLA = "frontend/src/"
INFORMES = {"servidor": "coverage/servidor.info", "pantalla": "frontend/coverage/lcov.info"}
INFORME_CONJUNTO = "coverage/lcov.info"
MINIMO = 80
# Menos que los 10 minutos del CI, para que una suite colgada llegue a mostrar su salida.
LIMITE_SEGUNDOS = 480
MEDIDAS = {"líneas": ("LH", "LF"), "ramas": ("BRH", "BRF"), "funciones": ("FNH", "FNF")}


class Suite(NamedTuple):
    nombre: str
    comando: list[str]
    carpeta: Path


class Resultado(NamedTuple):
    codigo: int
    salida: str


Ejecutor = Callable[[list[Suite]], list[Resultado]]


def ejecutar(suites: list[Suite], limite: int = LIMITE_SEGUNDOS) -> list[Resultado]:
    """Corre las suites a la vez y devuelve sus resultados en el mismo orden."""

    def correr_una(suite: Suite) -> Resultado:
        try:
            proceso = subprocess.run(
                suite.comando,
                cwd=suite.carpeta,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=limite,
                check=False,
            )
        except OSError as error:
            return Resultado(1, f"No se pudo iniciar: {error}")
        except subprocess.TimeoutExpired as error:
            parcial = (error.stdout or b"").decode("utf-8", "replace")
            return Resultado(1, f"{parcial}\nSe cortó a los {limite} segundos.")
        return Resultado(proceso.returncode, proceso.stdout.decode("utf-8", "replace"))

    with ThreadPoolExecutor() as hilos:
        return list(hilos.map(correr_una, suites))


def suite_servidor(raiz: Path, *argumentos: str) -> Suite:
    return Suite("Servidor", [sys.executable, "-m", "pytest", *argumentos], raiz)


def suite_pantalla(raiz: Path, *argumentos: str) -> Suite:
    return Suite("Pantalla", [str(raiz / VITEST), "run", *argumentos], raiz / "frontend")


def informar_error(mensaje: str) -> None:
    print(mensaje, file=sys.stderr)


def correr(raiz: Path, suites: list[Suite], ejecutor: Ejecutor) -> int:
    """Corre las suites, muestra sus salidas por separado y devuelve el código conjunto."""
    if any(suite.nombre == "Pantalla" for suite in suites) and not (raiz / VITEST).exists():
        informar_error(f"Faltan las dependencias de la pantalla. Instalalas: {INSTALAR_PANTALLA}")
        return 127
    codigo = 0
    for suite, resultado in zip(suites, ejecutor(suites), strict=True):
        print(f"===== {suite.nombre} =====\n{resultado.salida}", flush=True)
        if resultado.codigo != 0:
            informar_error(f"{suite.nombre}: terminó con código {resultado.codigo}")
            codigo = 1
    return codigo


def unir_informes(servidor: str, pantalla: str) -> str:
    """Une los dos LCOV, con las rutas de la pantalla relativas a la raíz del proyecto."""
    return servidor + re.sub(r"^SF:", "SF:frontend/", pantalla, flags=re.MULTILINE)


def medidas_insuficientes(lcov: str) -> list[str]:
    """Describe cada medida del LCOV que no llega al mínimo."""
    insuficientes = []
    for medida, campos in MEDIDAS.items():
        cubiertos, total = (
            sum(int(valor) for valor in re.findall(rf"^{campo}:(\d+)$", lcov, re.MULTILINE))
            for campo in campos
        )
        porcentaje = 100 * cubiertos / total if total else 0.0
        if porcentaje < MINIMO:
            insuficientes.append(f"{medida}: {porcentaje:.2f} % ({cubiertos} de {total})")
    return insuficientes


def correr_partes(raiz: Path, partes: list[str], ejecutor: Ejecutor) -> int:
    """Corre las suites completas, une su cobertura y controla el mínimo del servidor."""
    informes = {parte: raiz / INFORMES[parte] for parte in partes}
    conjunto = raiz / INFORME_CONJUNTO
    ambas = len(partes) == len(INFORMES)
    # Un reporte de una corrida anterior no puede pasar por el de esta.
    for anterior in [*informes.values(), *([conjunto] if ambas else [])]:
        anterior.unlink(missing_ok=True)

    suites = {
        "servidor": suite_servidor(raiz, f"--cov-report=lcov:{INFORMES['servidor']}"),
        "pantalla": suite_pantalla(raiz, "--coverage"),
    }
    codigo = correr(raiz, [suites[parte] for parte in partes], ejecutor)
    if codigo != 0:
        return codigo

    faltantes = [INFORMES[parte] for parte, ruta in informes.items() if not ruta.is_file()]
    if faltantes:
        informar_error(f"Falta el reporte de cobertura: {', '.join(faltantes)}")
        return 1

    textos = {parte: ruta.read_text(encoding="utf-8") for parte, ruta in informes.items()}
    if ambas:
        conjunto.write_text(unir_informes(**textos), encoding="utf-8")
    insuficientes = medidas_insuficientes(textos["servidor"]) if "servidor" in textos else []
    for medida in insuficientes:
        informar_error(f"Cobertura del servidor menor al {MINIMO} %, {medida}")
    return 1 if insuficientes else 0


def tests_ejecutados(informe: Path) -> set[tuple[Path, str]]:
    """Archivo y nombre de cada test que Vitest ejecutó, según su reporte JSON."""
    if not informe.is_file():
        return set()
    return {
        (Path(archivo["name"]).resolve(), test["title"])
        for archivo in json.loads(informe.read_text(encoding="utf-8"))["testResults"]
        for test in archivo["assertionResults"]
        if test["status"] in ("passed", "failed")
    }


def correr_elegidos(raiz: Path, tests: list[str], ejecutor: Ejecutor) -> int:
    """Reparte los tests entre las dos herramientas, sin medir la cobertura de la pantalla."""
    de_pantalla = {
        test: test.removeprefix("frontend/").split("::", 1)
        for test in tests
        if test.startswith(TESTS_PANTALLA) and "::" in test
    }
    de_servidor = [test for test in tests if test not in de_pantalla]
    suites = [suite_servidor(raiz, *de_servidor)] if de_servidor else []
    if not de_pantalla:
        return correr(raiz, suites, ejecutor)

    archivos = dict.fromkeys(archivo for archivo, _ in de_pantalla.values())
    nombres = dict.fromkeys(re.escape(nombre) for _, nombre in de_pantalla.values())
    with TemporaryDirectory() as temporal:
        informe = Path(temporal, "vitest.json")
        vitest = suite_pantalla(
            raiz,
            *archivos,
            f"--testNamePattern=({'|'.join(nombres)})$",
            "--reporter=default",
            "--reporter=json",
            f"--outputFile.json={informe}",
        )
        codigo = correr(raiz, [*suites, vitest], ejecutor)
        ejecutados = tests_ejecutados(informe)
    if codigo == 127:
        return codigo

    # Vitest termina en 0 aunque ningún test coincida con el nombre pedido.
    for test, (archivo, nombre) in de_pantalla.items():
        if ((raiz / "frontend" / archivo).resolve(), nombre) not in ejecutados:
            informar_error(f"No se ejecutó: {test}")
            codigo = 1
    return codigo


def identificador(texto: str) -> str:
    # Pytest toma como opciones lo que empieza con "-" y el contenido de "@archivo".
    if texto.startswith(("-", "@")):
        raise argparse.ArgumentTypeError(f"identificador de test inválido: {texto}")
    return texto


def main(
    argumentos: list[str] | None = None, raiz: Path = RAIZ, ejecutor: Ejecutor = ejecutar
) -> int:
    lector = argparse.ArgumentParser(description=__doc__)
    lector.add_argument(
        "--parte",
        choices=[*INFORMES, "todas"],
        default="todas",
        help="suite que se corre cuando no se eligen tests",
    )
    lector.add_argument("tests", nargs="*", type=identificador, metavar="test")
    opciones = lector.parse_args(argumentos)
    if opciones.tests:
        return correr_elegidos(raiz, opciones.tests, ejecutor)
    partes = list(INFORMES) if opciones.parte == "todas" else [opciones.parte]
    return correr_partes(raiz, partes, ejecutor)


if __name__ == "__main__":
    sys.exit(main())
