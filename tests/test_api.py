from math import ceil
from pathlib import Path
from time import perf_counter

import pytest
from fastapi.testclient import TestClient

from app.almacenamiento import RUTA_OPERACIONES, cargar_operaciones
from app.main import app, crear_app

RUTAS_CON_ID = ["/api/operacion", "/api/diagnostico"]
IDS = ["OP-0001", "OP-0002", "OP-0003", "OP-0004", "OP-0005"]

LISTA_ESPERADA = [
    {
        "id": "OP-0001",
        "estado": "fallida",
        "momento": "2026-01-05T09:15:00-03:00",
        "ultimo_evento": "rechazo en origen",
        "codigos_motivo": ["AM04"],
    },
    {
        "id": "OP-0002",
        "estado": "OK",
        "momento": "2026-01-05T10:30:00-03:00",
        "ultimo_evento": "acreditación en destino",
        "codigos_motivo": [],
    },
    {
        "id": "OP-0003",
        "estado": "fallida",
        "momento": "2026-01-05T11:45:00-03:00",
        "ultimo_evento": "rechazo en origen",
        "codigos_motivo": ["AM04"],
    },
    {
        "id": "OP-0004",
        "estado": "fallida",
        "momento": "2026-01-05T14:20:00-03:00",
        "ultimo_evento": "reversa del débito",
        "codigos_motivo": [],
    },
    {
        "id": "OP-0005",
        "estado": "fallida",
        "momento": "2026-01-05T16:05:00-03:00",
        "ultimo_evento": "reversa del débito",
        "codigos_motivo": ["AC01"],
    },
]


def crear_cliente(carpeta_web: Path) -> TestClient:
    return TestClient(crear_app(cargar_operaciones(RUTA_OPERACIONES), carpeta_web))


@pytest.fixture
def cliente(tmp_path: Path) -> TestClient:
    return crear_cliente(tmp_path / "sin_compilar")


@pytest.fixture
def carpeta_web(tmp_path: Path) -> Path:
    carpeta = tmp_path / "dist"
    (carpeta / "assets").mkdir(parents=True)
    (carpeta / "index.html").write_text("<h1>PayTrace</h1>", encoding="utf-8")
    (carpeta / "assets" / "app.js").write_text("const a = 1;", encoding="utf-8")
    (tmp_path / "secreto.txt").write_text("fuera de la pantalla", encoding="utf-8")
    return carpeta


def test_lista_operaciones_con_estado(cliente):
    respuesta = cliente.get("/api/operaciones")

    assert respuesta.status_code == 200
    assert respuesta.json() == LISTA_ESPERADA


def test_app_usa_los_datos_reales():
    respuesta = TestClient(app).get("/api/operaciones")

    assert respuesta.status_code == 200
    assert respuesta.json() == LISTA_ESPERADA


def test_operacion_existente_sin_diagnostico(cliente):
    respuesta = cliente.get("/api/operacion", params={"id": "OP-0001"})

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "id": "OP-0001",
        "estado": "fallida",
        "trace": [
            {
                "id": "EV-0101",
                "tipo": "orden enviada",
                "codigo_motivo": None,
                "momento": "2026-01-05T09:15:00-03:00",
                "emisor": "origen",
            },
            {
                "id": "EV-0102",
                "tipo": "rechazo en origen",
                "codigo_motivo": "AM04",
                "momento": "2026-01-05T09:15:01-03:00",
                "emisor": "origen",
            },
        ],
    }


@pytest.mark.parametrize("ruta", RUTAS_CON_ID)
def test_operacion_no_encontrada_404(cliente, ruta):
    respuesta = cliente.get(ruta, params={"id": "OP-9999"})

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Operación no encontrada"}


@pytest.mark.parametrize("ruta", RUTAS_CON_ID)
@pytest.mark.parametrize(
    "parametros",
    [
        {"id": "op1"},
        {"id": "op-0001"},
        {"id": ""},
        {},
        {"id": "OP-0001\n"},
        {"id": "OP-٠٠٠١"},
        {"id": "OP-00011"},
        {"id": "../OP-0001"},
    ],
    ids=[
        "op1",
        "minusculas",
        "vacio",
        "ausente",
        "salto_de_linea",
        "digitos_no_ascii",
        "largo",
        "con_barra",
    ],
)
def test_id_invalido_422(cliente, ruta, parametros):
    respuesta = cliente.get(ruta, params=parametros)

    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "Ingresá un ID con formato OP-0000"}


def test_trace_en_orden_con_datos(cliente):
    respuesta = cliente.get("/api/operacion", params={"id": "OP-0005"})

    assert respuesta.status_code == 200
    eventos = [
        (e["id"], e["momento"], e["tipo"], e["emisor"], e["codigo_motivo"])
        for e in respuesta.json()["trace"]
    ]
    assert eventos == [
        ("EV-0501", "2026-01-05T16:05:00-03:00", "orden enviada", "origen", None),
        ("EV-0502", "2026-01-05T16:05:01-03:00", "débito en origen", "origen", None),
        (
            "EV-0503",
            "2026-01-05T16:05:04-03:00",
            "rechazo del banco destino",
            "banco destino",
            "AC01",
        ),
        ("EV-0504", "2026-01-05T16:05:09-03:00", "reversa del débito", "origen", None),
    ]


@pytest.mark.parametrize(
    ("id_operacion", "diagnostico"),
    [
        (
            "OP-0001",
            {
                "causa": "fondos insuficientes",
                "eventos_citados": ["EV-0102"],
                "recomendacion": (
                    "Avisar al cliente que no tenía saldo. No se debitó nada"
                ),
                "evidencia_recomendacion": [],
            },
        ),
        (
            "OP-0003",
            {
                "causa": "no concluyente",
                "eventos_citados": ["EV-0302", "EV-0303"],
                "recomendacion": (
                    "Evidencia contradictoria: "
                    "revisar manualmente los eventos citados"
                ),
                "evidencia_recomendacion": [],
            },
        ),
        (
            "OP-0004",
            {
                "causa": "no concluyente",
                "eventos_citados": [],
                "recomendacion": (
                    "Pedir los logs del proveedor desde el último evento conocido"
                ),
                "evidencia_recomendacion": [],
            },
        ),
    ],
)
def test_diagnostico_igual_al_motor(cliente, id_operacion, diagnostico):
    respuesta = cliente.get("/api/diagnostico", params={"id": id_operacion})

    assert respuesta.status_code == 200
    assert respuesta.json() == {"diagnostico": diagnostico, "aviso": None}


def test_operacion_ok_recibe_aviso(cliente):
    respuesta = cliente.get("/api/diagnostico", params={"id": "OP-0002"})

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "diagnostico": None,
        "aviso": "La operación no tiene un fallo para investigar",
    }


def test_caso_no_cubierto_recibe_aviso(cliente):
    respuesta = cliente.get("/api/diagnostico", params={"id": "OP-0005"})

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "diagnostico": None,
        "aviso": "Caso no cubierto: esta versión todavía no lo diagnostica",
    }


@pytest.mark.parametrize(
    ("ruta", "campo"),
    [
        ("/api/operacion", "trace"),
        ("/api/diagnostico", "diagnostico"),
        ("/api/operaciones", "ultimo_evento"),
    ],
)
def test_responde_en_dos_segundos_p95(cliente, ruta, campo):
    duraciones = []
    for id_operacion in IDS:
        for _ in range(20):
            inicio = perf_counter()
            # La lista ignora el ID.
            respuesta = cliente.get(ruta, params={"id": id_operacion})
            duraciones.append(perf_counter() - inicio)
            assert respuesta.status_code == 200
            # El tiempo solo vale si la respuesta trae los datos pedidos.
            assert f'"{campo}":' in respuesta.text

    # El menor tiempo que cubre al menos el 95 % de los pedidos.
    p95 = sorted(duraciones)[ceil(len(duraciones) * 0.95) - 1]
    print(f"p95 de {ruta}: {p95 * 1000:.1f} ms en {len(duraciones)} pedidos")
    assert len(duraciones) == 100
    assert p95 <= 2


@pytest.mark.parametrize(
    ("url", "codigo"),
    [
        ("/api/operaciones", 200),
        ("/api/operacion?id=OP-0001", 200),
        ("/api/diagnostico?id=OP-0001", 200),
        ("/api/operacion?id=OP-9999", 404),
        ("/api/diagnostico?id=op1", 422),
        ("/", 200),
        ("/assets/app.js", 200),
        ("/no-existe", 404),
    ],
)
def test_encabezados_impiden_conexiones_externas(carpeta_web, url, codigo):
    respuesta = crear_cliente(carpeta_web).get(
        url, headers={"Origin": "https://otro-sitio.example"}
    )

    assert respuesta.status_code == codigo
    assert respuesta.headers.get("content-security-policy") == (
        "default-src 'self'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'"
    )
    assert respuesta.headers.get("x-content-type-options") == "nosniff"
    assert "access-control-allow-origin" not in respuesta.headers


@pytest.mark.parametrize("ruta", ["/docs", "/redoc", "/openapi.json"])
def test_sin_documentacion_automatica(cliente, ruta):
    assert cliente.get(ruta).status_code == 404


def test_sirve_la_pantalla_compilada(carpeta_web, tmp_path):
    cliente = crear_cliente(carpeta_web)

    pantalla = cliente.get("/")
    assert pantalla.status_code == 200
    assert pantalla.headers["content-type"].startswith("text/html")
    assert pantalla.text == "<h1>PayTrace</h1>"
    assert cliente.get("/assets/app.js").text == "const a = 1;"
    # La pantalla no tapa la API ni deja leer archivos de afuera.
    assert cliente.get("/api/operaciones").json() == LISTA_ESPERADA
    assert cliente.get("/%2e%2e/secreto.txt").status_code == 404

    sin_compilar = crear_cliente(tmp_path / "sin_compilar")
    assert sin_compilar.get("/").status_code == 404
    assert sin_compilar.get("/api/operaciones").json() == LISTA_ESPERADA
