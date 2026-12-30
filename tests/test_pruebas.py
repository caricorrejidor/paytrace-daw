import json
import runpy
import sys
from importlib import import_module
from inspect import signature
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parent.parent
VITEST = Path("frontend", "node_modules", ".bin", "vitest")
LCOV_PANTALLA = (
    "TN:\nSF:src/App.tsx\nFN:3,App\nFNDA:1,App\nDA:3,1\nend_of_record\n"
    "TN:\nSF:src/api.ts\nDA:1,1\nend_of_record\n"
)


def cargar_pruebas() -> ModuleType:
    """Se importa dentro de cada test, para que un módulo faltante no corte la recolección."""
    return import_module("scripts.pruebas")


def lcov_servidor(lineas: int = 10, ramas: int = 10, funciones: int = 10) -> str:
    """Reporte de dos archivos: suman diez elementos por medida y los cubiertos indicados.

    El primero se cubre antes que el segundo, así que mirar uno solo da otro porcentaje.
    """

    def registro(archivo: str, ln: int, fn: int, rm: int) -> str:
        return (
            f"SF:{archivo}\nDA:1,1\nLF:5\nLH:{ln}\nFNF:5\nFNH:{fn}\nBRF:5\nBRH:{rm}\n"
            "end_of_record\n"
        )

    medidas = (lineas, funciones, ramas)
    primero = [min(5, cubiertos) for cubiertos in medidas]
    segundo = [total - parte for total, parte in zip(medidas, primero, strict=True)]
    return registro("app/dominio.py", *primero) + registro("app/main.py", *segundo)


LCOV_SERVIDOR = lcov_servidor()


def crear_proyecto(raiz: Path) -> Path:
    vitest = raiz / VITEST
    vitest.parent.mkdir(parents=True)
    vitest.touch()
    return raiz


class EjecutorFalso:
    """Reemplaza a las suites: escribe los reportes que ellas dejarían y anota lo pedido."""

    def __init__(
        self,
        raiz: Path,
        servidor: str | None = LCOV_SERVIDOR,
        pantalla: str | None = LCOV_PANTALLA,
        codigos: dict[str, int] | None = None,
        ejecutados: dict[str, str] | None = None,
        archivo: str = "frontend/src/App.test.tsx",
    ) -> None:
        self.raiz = raiz
        self.informes = {"servidor": servidor, "pantalla": pantalla}
        self.archivo = archivo
        self.codigos = codigos or {}
        self.ejecutados = ejecutados
        self.suites: dict[str, Any] = {}

    def __call__(self, suites: list[Any]) -> list[Any]:
        resultados = []
        for suite in suites:
            parte = "servidor" if suite.comando[0] == sys.executable else "pantalla"
            self.suites[parte] = suite
            self._escribir_informes(parte, suite.comando)
            codigo = self.codigos.get(parte, 0)
            salida = f"salida de {parte}: test_roto_{parte}" if codigo else f"salida de {parte}"
            resultados.append(cargar_pruebas().Resultado(codigo, salida))
        return resultados

    def _escribir_informes(self, parte: str, comando: list[str]) -> None:
        json_pedido = [a.partition("=")[2] for a in comando if a.startswith("--outputFile")]
        if json_pedido and self.ejecutados is not None:
            tests = [
                {"title": nombre, "status": estado}
                for nombre, estado in self.ejecutados.items()
            ]
            archivo = str(self.raiz / self.archivo)
            datos = {"testResults": [{"name": archivo, "assertionResults": tests}]}
            Path(json_pedido[0]).write_text(json.dumps(datos), encoding="utf-8")
        # El del servidor va a la ruta pedida; el de la pantalla, a la que fija Vitest.
        rutas = [a.partition("lcov:")[2] for a in comando if a.startswith("--cov-report=lcov:")]
        if "--coverage" in comando:
            rutas.append("frontend/coverage/lcov.info")
        informe = self.informes[parte]
        if informe is not None:
            for ruta in rutas:
                (self.raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
                (self.raiz / ruta).write_text(informe, encoding="utf-8")


def test_reporte_conjunto_con_ambas_partes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pruebas = cargar_pruebas()
    raiz = crear_proyecto(tmp_path)
    ejecutor = EjecutorFalso(raiz)

    assert pruebas.main([], raiz, ejecutor) == 0

    conjunto = (raiz / "coverage/lcov.info").read_text(encoding="utf-8")
    assert conjunto == lcov_servidor() + LCOV_PANTALLA.replace("SF:src/", "SF:frontend/src/")
    assert ejecutor.suites["servidor"].comando[:3] == [sys.executable, "-m", "pytest"]
    assert ejecutor.suites["servidor"].carpeta == raiz
    assert ejecutor.suites["pantalla"].comando == [str(raiz / VITEST), "run", "--coverage"]
    assert ejecutor.suites["pantalla"].carpeta == raiz / "frontend"
    salida = capsys.readouterr().out
    assert "salida de servidor" in salida
    assert "salida de pantalla" in salida

    # Una sola parte no toca el reporte conjunto.
    for parte in ("servidor", "pantalla"):
        ejecutor = EjecutorFalso(raiz)
        assert pruebas.main(["--parte", parte], raiz, ejecutor) == 0
        assert list(ejecutor.suites) == [parte]
        assert (raiz / "coverage/lcov.info").read_text(encoding="utf-8") == conjunto


def test_reparto_de_tests_elegidos(tmp_path: Path) -> None:
    pruebas = cargar_pruebas()
    raiz = crear_proyecto(tmp_path)
    conjunto = raiz / "coverage/lcov.info"
    conjunto.parent.mkdir()
    conjunto.write_text("anterior", encoding="utf-8")
    del_servidor = "tests/test_api.py::test_lista[a.b]"
    ejecutor = EjecutorFalso(
        raiz, servidor=lcov_servidor(lineas=0), ejecutados={"suma (a+b)": "passed", "x": "passed"}
    )

    codigo = pruebas.main(
        [
            "frontend/src/App.test.tsx::suma (a+b)",
            del_servidor,
            "frontend/src/App.test.tsx::x",
        ],
        raiz,
        ejecutor,
    )

    assert codigo == 0
    assert ejecutor.suites["servidor"].comando == [sys.executable, "-m", "pytest", del_servidor]
    comando = ejecutor.suites["pantalla"].comando
    assert comando[:3] == [str(raiz / VITEST), "run", "src/App.test.tsx"]
    assert comando.count("src/App.test.tsx") == 1
    assert r"--testNamePattern=(suma\ \(a\+b\)|x)$" in comando
    assert "--coverage" not in comando
    assert conjunto.read_text(encoding="utf-8") == "anterior"

    # Con tests de una sola parte, la otra herramienta no se inicia.
    ejecutor = EjecutorFalso(raiz)
    assert pruebas.main([del_servidor], raiz, ejecutor) == 0
    assert list(ejecutor.suites) == ["servidor"]


@pytest.mark.parametrize("parte", ["servidor", "pantalla"])
def test_suite_fallida_termina_con_error(
    parte: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pruebas = cargar_pruebas()
    raiz = crear_proyecto(tmp_path)
    conjunto = raiz / "coverage/lcov.info"
    conjunto.parent.mkdir()
    conjunto.write_text("anterior", encoding="utf-8")

    assert pruebas.main([], raiz, EjecutorFalso(raiz, codigos={parte: 3})) == 1

    salida = capsys.readouterr().out
    assert "salida de servidor" in salida
    assert "salida de pantalla" in salida
    assert f"test_roto_{parte}" in salida
    assert not conjunto.exists()


@pytest.mark.parametrize(
    ("medida", "aviso"),
    [("lineas", "líneas"), ("ramas", "ramas"), ("funciones", "funciones")],
)
def test_cobertura_insuficiente_rechazada(
    medida: str, aviso: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pruebas = cargar_pruebas()
    raiz = crear_proyecto(tmp_path)

    justo = EjecutorFalso(raiz, servidor=lcov_servidor(**{medida: 8}))
    assert pruebas.main(["--parte", "servidor"], raiz, justo) == 0
    capsys.readouterr()

    escaso = EjecutorFalso(raiz, servidor=lcov_servidor(**{medida: 7}))
    assert pruebas.main(["--parte", "servidor"], raiz, escaso) == 1
    errores = capsys.readouterr().err
    assert f"{aviso}: 70.00 %" in errores
    assert len(errores.splitlines()) == 1

    # Un reporte sin datos no demuestra ninguna cobertura.
    vacio = EjecutorFalso(raiz, servidor="")
    assert pruebas.main(["--parte", "servidor"], raiz, vacio) == 1
    assert f"{aviso}: 0.00 %" in capsys.readouterr().err


def test_dependencias_de_pantalla_faltantes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pruebas = cargar_pruebas()
    ejecutor = EjecutorFalso(tmp_path)

    for argumentos in ([], ["--parte", "pantalla"], ["frontend/src/App.test.tsx::x"]):
        assert pruebas.main(argumentos, tmp_path, ejecutor) == 127
        assert "npm --prefix frontend ci --ignore-scripts" in capsys.readouterr().err
    assert ejecutor.suites == {}

    # El servidor no necesita las dependencias de la pantalla.
    assert pruebas.main(["--parte", "servidor"], tmp_path, ejecutor) == 0


@pytest.mark.parametrize(
    ("parte", "informe"),
    [("servidor", "coverage/servidor.info"), ("pantalla", "frontend/coverage/lcov.info")],
)
def test_reporte_faltante_es_error(
    parte: str, informe: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pruebas = cargar_pruebas()
    raiz = crear_proyecto(tmp_path)
    # Primero una corrida completa: sus reportes no pueden pasar por los de la siguiente.
    assert pruebas.main([], raiz, EjecutorFalso(raiz)) == 0
    capsys.readouterr()

    assert pruebas.main([], raiz, EjecutorFalso(raiz, **{parte: None})) == 1

    assert f"Falta el reporte de cobertura: {informe}\n" in capsys.readouterr().err
    assert not (raiz / "coverage/lcov.info").exists()


@pytest.mark.parametrize(
    "argumentos",
    [
        ["--", "-x"],
        ["--desconocida"],
        ["--parte", "otra"],
        ["--", "tests/a.py", "-k"],
        # Pytest lee las opciones que haya dentro de ese archivo.
        ["@opciones.txt"],
    ],
)
def test_identificador_invalido_rechazado(
    argumentos: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pruebas = cargar_pruebas()
    ejecutor = EjecutorFalso(tmp_path)

    with pytest.raises(SystemExit) as error:
        pruebas.main(argumentos, tmp_path, ejecutor)

    assert error.value.code == 2
    assert ejecutor.suites == {}

    # El mismo rechazo desde la línea de comandos.
    monkeypatch.setattr(sys, "argv", ["pruebas.py", *argumentos])
    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(RAIZ / "scripts/pruebas.py"), run_name="__main__")
    assert error.value.code == 2


@pytest.mark.parametrize(
    ("ejecutados", "codigo"),
    [
        ({"x": "passed"}, 0),
        ({"x": "skipped"}, 1),
        # Termina igual que el pedido, así que Vitest lo ejecuta en su lugar.
        ({"otro x": "passed"}, 1),
        (None, 1),
    ],
)
def test_elegido_inexistente_es_error(
    ejecutados: dict[str, str] | None,
    codigo: int,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    pruebas = cargar_pruebas()
    raiz = crear_proyecto(tmp_path)
    test = "frontend/src/App.test.tsx::x"

    assert pruebas.main([test], raiz, EjecutorFalso(raiz, ejecutados=ejecutados)) == codigo

    assert (f"No se ejecutó: {test}" in capsys.readouterr().err) == (codigo == 1)

    # Un test con el mismo nombre en otro archivo no reemplaza al pedido.
    ajeno = EjecutorFalso(raiz, ejecutados={"x": "passed"}, archivo="frontend/src/Otro.test.tsx")
    assert pruebas.main([test], raiz, ajeno) == 1


def test_lcov_con_funciones_compatibles(tmp_path: Path) -> None:
    conftest = import_module("tests.conftest")
    original = (
        "SF:app/main.py\nDA:28,1\nBRDA:29,0,jump to line 30,1\n"
        "FN:28,64,crear_app\nFNDA:1,crear_app\nFN:7,ya_compatible\nFNF:2\nFNH:1\nend_of_record\n"
    )
    esperado = original.replace("FN:28,64,crear_app", "FN:28,crear_app")

    assert conftest.normalizar_lcov(original) == esperado

    # Al terminar Pytest se convierte el archivo pedido, y solo si existe.
    informe = tmp_path / "lcov.info"
    for informes in ({}, {"lcov": str(informe)}):
        conftest.pytest_unconfigure(SimpleNamespace(option=SimpleNamespace(cov_report=informes)))
        assert not informe.exists()
    informe.write_text(original, encoding="utf-8")
    conftest.pytest_unconfigure(
        SimpleNamespace(option=SimpleNamespace(cov_report={"lcov": str(informe)}))
    )
    assert informe.read_text(encoding="utf-8") == esperado


def test_ejecutar_procesos_reales(tmp_path: Path) -> None:
    pruebas = cargar_pruebas()
    # Cada proceso espera el archivo del otro: solo terminan bien si corren a la vez.
    codigo = (
        "import pathlib, sys, time\n"
        "propio, ajeno, final = sys.argv[1:]\n"
        "pathlib.Path(propio).touch()\n"
        "limite = time.monotonic() + 20\n"
        "while not pathlib.Path(ajeno).exists():\n"
        "    if time.monotonic() > limite: sys.exit(99)\n"
        "    time.sleep(0.01)\n"
        "print('soy', propio)\n"
        "print('error de', propio, file=sys.stderr)\n"
        "sys.exit(int(final))\n"
    )
    suites = [
        pruebas.Suite("A", [sys.executable, "-c", codigo, "a", "b", "3"], tmp_path),
        pruebas.Suite("B", [sys.executable, "-c", codigo, "b", "a", "0"], tmp_path),
    ]

    resultados = pruebas.ejecutar(suites)

    assert [resultado.codigo for resultado in resultados] == [3, 0]
    for resultado, nombre in zip(resultados, "ab", strict=True):
        assert f"soy {nombre}" in resultado.salida
        assert f"error de {nombre}" in resultado.salida
        assert (tmp_path / nombre).exists()


def test_proceso_que_no_inicia_es_error(tmp_path: Path) -> None:
    pruebas = cargar_pruebas()
    suites = [
        pruebas.Suite("A", [str(tmp_path / "inexistente")], tmp_path),
        pruebas.Suite("B", [sys.executable, "-c", "print('salida de B')"], tmp_path),
    ]

    fallida, sana = pruebas.ejecutar(suites)

    assert fallida.codigo != 0
    assert "No se pudo iniciar" in fallida.salida
    assert "inexistente" in fallida.salida
    # La salida de la otra suite no se pierde.
    assert sana.codigo == 0
    assert "salida de B" in sana.salida


def test_suite_colgada_termina_con_error(tmp_path: Path) -> None:
    pruebas = cargar_pruebas()
    codigo = "import time; print('último test', flush=True); time.sleep(60)"
    suite = pruebas.Suite("A", [sys.executable, "-c", codigo], tmp_path)

    (resultado,) = pruebas.ejecutar([suite], limite=2)

    assert resultado.codigo != 0
    assert "último test" in resultado.salida
    assert "Se cortó a los 2 segundos" in resultado.salida
    # El CI corta a los 10 minutos: el límite propio tiene que llegar antes.
    assert signature(pruebas.ejecutar).parameters["limite"].default < 600
