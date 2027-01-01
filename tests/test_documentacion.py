"""Comprueba el resumen del M7 y el índice de hitos del curso, sin usar la red.

Exige lo mínimo: se pueden agregar temas, módulos y enlaces sin cambiar estos tests.
"""

import re
from pathlib import Path
from urllib.parse import unquote

import pytest

RAIZ = Path(__file__).resolve().parent.parent
APRENDIZAJES = RAIZ / "docs" / "aprendizajes-m7.md"
HITOS = RAIZ / "docs" / "hitos-del-curso.md"

RESUMEN = "## Resumen integrador del M7"
TEMAS = [
    "Pull Requests y trazabilidad",
    "Integración continua y gates automáticos",
    "Protección de ramas",
    "Code review asistido por IA",
    "Revisión humana y decisiones por riesgo",
    "Seguridad del código generado",
    "Harness Engineering y confiabilidad de las evidencias",
    "Limitaciones descubiertas en DAW",
]
MODULOS = [f"M{numero}" for numero in range(1, 8)]
PENDIENTE = "Pendiente de confirmación"
# Un enlace de Markdown, con título opcional. No cubre enlaces por referencia, en HTML ni con
# espacios en el destino, y toma como reales los ejemplos en bloques indentados o con ~~~.
ENLACE = re.compile(r"""\]\(<?([^)\s>]+)>?(?:\s+["'][^"']*["'])?\)""")
# Un módulo ficticio, para no chocar con los que se agreguen de verdad.
FICTICIO = "M99"


def leer(documento: Path) -> str:
    assert documento.is_file(), f"Falta {documento.relative_to(RAIZ)}"
    return documento.read_text(encoding="utf-8")


def reemplazar(texto: str, original: str, nuevo: str) -> str:
    """Cambia la primera aparición y falla si no existe: una copia igual no prueba nada."""
    assert original in texto, f"El documento no contiene {original!r}"
    return texto.replace(original, nuevo, 1)


def titulo_del_tema(texto: str, tema: str) -> str:
    """La línea del título, con el número que tenga: los temas se pueden reordenar."""
    encontrado = re.search(rf"^### (\d+\. )?{re.escape(tema)}$", texto, flags=re.MULTILINE)
    assert encontrado, f"El documento no contiene el tema {tema!r}"
    return f"{encontrado[0]}\n"


def buscar_problemas_del_resumen(texto: str) -> list[str]:
    """Cada tema debe tener su título dentro del resumen y al menos un enlace a su evidencia."""
    _, encontrado, resto = texto.partition(f"{RESUMEN}\n")
    if not encontrado:
        return ["Falta el resumen integrador"]

    resumen = re.split(r"^## ", resto, maxsplit=1, flags=re.MULTILINE)[0]
    temas = {}
    for seccion in re.split(r"^### ", resumen, flags=re.MULTILINE)[1:]:
        titulo, _, contenido = seccion.partition("\n")
        temas[re.sub(r"^\d+\. ", "", titulo.strip())] = contenido
    return [f"Falta el tema {tema!r}" for tema in TEMAS if tema not in temas] + [
        f"El tema {tema!r} no enlaza su evidencia"
        for tema in TEMAS
        if tema in temas and not ENLACE.search(temas[tema])
    ]


def es_encabezado_de_hitos(celdas: list[str]) -> bool:
    return {"Módulo", "Commit", "Certeza"} <= set(celdas)


def leer_celdas(linea: str) -> list[str]:
    return [celda.strip() for celda in re.split(r"(?<!\\)\|", linea)[1:-1]]


def leer_hitos(texto: str) -> list[dict[str, str]]:
    """Las filas de la tabla de módulos, por nombre de columna."""
    hitos = []
    columnas: list[str] = []
    for linea in texto.splitlines():
        celdas = leer_celdas(linea)
        if es_encabezado_de_hitos(celdas):
            columnas = celdas
        elif not celdas:
            columnas = []
        elif columnas and not re.fullmatch(r":?-+:?", celdas[0]):
            hitos.append(dict(zip(columnas, celdas, strict=False)))
    return hitos


def agregar_modulo_ficticio(texto: str, commit: str, certeza: str) -> str:
    """Suma una fila con las columnas que tenga la tabla, sin depender de su cantidad ni orden."""
    lineas = texto.splitlines()
    for numero, linea in enumerate(lineas):
        columnas = leer_celdas(linea)
        if es_encabezado_de_hitos(columnas):
            valores = {"Módulo": FICTICIO, "Commit": commit, "Certeza": certeza}
            fila = " | ".join(valores.get(columna, "Ninguno") for columna in columnas)
            return "\n".join([*lineas[: numero + 2], f"| {fila} |", *lineas[numero + 2 :]])
    raise AssertionError("El documento no tiene la tabla de módulos")


def buscar_problemas_de_los_hitos(texto: str) -> list[str]:
    """Un hito con varios commits posibles todavía no se confirmó, y tiene que decirlo."""
    hitos = leer_hitos(texto)
    nombres = [hito["Módulo"] for hito in hitos]
    problemas = [f"Falta el módulo {modulo}" for modulo in MODULOS if modulo not in nombres]
    problemas += [
        f"{modulo} aparece más de una vez"
        for modulo in dict.fromkeys(nombres)
        if nombres.count(modulo) > 1
    ]
    for hito in hitos:
        modulo = hito["Módulo"]
        certeza = hito.get("Certeza", "")
        # El texto del enlace y su dirección nombran el mismo commit: alcanza con el comienzo.
        commits = {sha[:7] for sha in re.findall(r"\b[0-9a-f]{7,40}\b", hito.get("Commit", ""))}
        if modulo in MODULOS and not commits:
            problemas.append(f"{modulo} no indica su commit")
        if modulo in MODULOS and not certeza:
            problemas.append(f"{modulo} no indica su certeza")
        if len(commits) > 1 and PENDIENTE not in certeza:
            problemas.append(f"{modulo} tiene varios commits posibles y no dice {PENDIENTE!r}")
    return problemas


def sin_bloques_de_codigo(texto: str) -> str:
    return re.sub(r"^```.*?^```$", "", texto, flags=re.MULTILINE | re.DOTALL)


def leer_secciones(texto: str) -> set[str]:
    """Los identificadores que GitHub da a los títulos: minúsculas, sin signos y con guiones."""
    secciones: set[str] = set()
    for titulo in re.findall(r"^#+ (.+)$", sin_bloques_de_codigo(texto), flags=re.MULTILINE):
        visible = ENLACE.sub("", titulo).lower()
        base = re.sub(r"[^\w\- ]", "", visible).replace(" ", "-")
        seccion, repetidos = base, 0
        while seccion in secciones:
            repetidos += 1
            seccion = f"{base}-{repetidos}"
        secciones.add(seccion)
    return secciones


def buscar_enlaces_rotos(texto: str, documento: Path) -> list[str]:
    """Los enlaces sin dirección web que no llevan a un archivo, carpeta o sección."""
    rotos = []
    sin_codigo = re.sub(r"`[^`\n]+`", "", sin_bloques_de_codigo(texto))
    for destino in ENLACE.findall(sin_codigo):
        if re.match(r"[a-z]+:", destino, flags=re.IGNORECASE):
            continue
        archivo, _, seccion = unquote(destino).partition("#")
        ruta = (documento.parent / archivo).resolve() if archivo else documento
        if not ruta.is_relative_to(RAIZ) or not ruta.exists():
            rotos.append(destino)
        elif seccion and ruta.suffix == ".md":
            contenido = leer(ruta) if archivo else texto
            if seccion not in leer_secciones(contenido):
                rotos.append(destino)
    return rotos


def test_resumen_con_los_ocho_temas() -> None:
    assert buscar_problemas_del_resumen(leer(APRENDIZAJES)) == []


@pytest.mark.parametrize("tema", TEMAS)
def test_tema_faltante_rechazado(tema: str) -> None:
    resumen = leer(APRENDIZAJES)
    sin_tema = reemplazar(resumen, titulo_del_tema(resumen, tema), "### Otro tema\n")

    assert buscar_problemas_del_resumen(sin_tema) == [f"Falta el tema {tema!r}"]


def test_enlace_vacio_no_es_evidencia() -> None:
    resumen = leer(APRENDIZAJES)
    titulo = titulo_del_tema(resumen, TEMAS[0])
    con_vacio = reemplazar(resumen, titulo, f"{titulo}\n[Vacío]()\n\n### Otro\n")

    assert buscar_problemas_del_resumen(con_vacio) == [
        f"El tema {TEMAS[0]!r} no enlaza su evidencia"
    ]


def test_hitos_de_m1_a_m7() -> None:
    assert buscar_problemas_de_los_hitos(leer(HITOS)) == []


@pytest.mark.parametrize("modulo", MODULOS)
def test_hito_faltante_rechazado(modulo: str) -> None:
    sin_modulo = leer(HITOS).replace(f"| {modulo} |", "| Otro |")

    assert buscar_problemas_de_los_hitos(sin_modulo) == [f"Falta el módulo {modulo}"]


@pytest.mark.parametrize("commit", ["`aaaaaaa` o `bbbbbbb`", "`aaaaaaa` o bbbbbbb"])
def test_hito_pendiente_sin_identificar_rechazado(commit: str) -> None:
    """Usa un módulo ficticio, para no depender de cuáles siguen pendientes."""
    hitos = leer(HITOS)
    pendiente = agregar_modulo_ficticio(hitos, commit, f"**{PENDIENTE}**")
    sin_identificar = agregar_modulo_ficticio(hitos, commit, "Confirmado")

    assert buscar_problemas_de_los_hitos(pendiente) == []
    assert buscar_problemas_de_los_hitos(sin_identificar) == [
        f"{FICTICIO} tiene varios commits posibles y no dice {PENDIENTE!r}"
    ]


def test_modulo_repetido_rechazado() -> None:
    una_vez = agregar_modulo_ficticio(leer(HITOS), "`aaaaaaa`", "Confirmado")
    repetido = agregar_modulo_ficticio(una_vez, "`bbbbbbb`", "Confirmado")

    assert buscar_problemas_de_los_hitos(repetido) == [f"{FICTICIO} aparece más de una vez"]


def test_hitos_en_dos_tablas_aceptados() -> None:
    tabla = "| Módulo | Commit | Certeza |\n|---|---|---|\n| M98 | `aaaaaaa` | Confirmado |"

    assert buscar_problemas_de_los_hitos(f"{leer(HITOS)}\n{tabla}\n") == []


@pytest.mark.parametrize("documento", [APRENDIZAJES, HITOS], ids=lambda ruta: ruta.name)
def test_enlaces_internos_validos(documento: Path) -> None:
    texto = leer(documento)

    assert re.search(r"\]\((?![a-z]+:)", texto), "El documento no tiene enlaces internos"
    assert buscar_enlaces_rotos(texto, documento) == []


@pytest.mark.parametrize(
    "destino",
    ["no-existe.md", "../../fuera.md", "#no-existe", "aprendizajes-m7.md#no-existe"],
)
def test_enlace_interno_roto_rechazado(destino: str) -> None:
    con_enlace_roto = f"{leer(HITOS)}\n[Roto]({destino})\n"

    assert buscar_enlaces_rotos(con_enlace_roto, HITOS) == [destino]


@pytest.mark.parametrize(
    "enlace", ['no-existe.md "Título"', "no-existe.md 'Título'", "<no-existe.md>"]
)
def test_otras_formas_de_enlace_roto_rechazadas(enlace: str) -> None:
    con_enlace_roto = f"{leer(HITOS)}\n[Roto]({enlace})\n"

    assert buscar_enlaces_rotos(con_enlace_roto, HITOS) == ["no-existe.md"]


@pytest.mark.parametrize(
    "agregado",
    [
        "[Línea](../tests/test_documentacion.py#L10)",
        "[Codificado](#m%C3%B3dulos)",
        "[Mayúsculas](HTTPS://example.com/)",
        "[Repetido](#versiones-1)\n\n## Versiones",
        "[Con enlace](#ver-módulos)\n\n## Ver [Módulos](#módulos)",
        "```markdown\n[Ejemplo](no-existe.md)\n```",
        "Se escribe `[Ejemplo](no-existe.md)`.",
    ],
)
def test_enlace_valido_aceptado(agregado: str) -> None:
    hitos = f"{leer(HITOS)}\n{agregado}\n"

    assert buscar_enlaces_rotos(hitos, HITOS) == []


def test_ampliaciones_aceptadas() -> None:
    """Un tema, un módulo y otra tabla nuevos no requieren cambiar estos tests."""
    resumen = leer(APRENDIZAJES)
    titulo = titulo_del_tema(resumen, TEMAS[0])
    con_tema = reemplazar(resumen, titulo, f"### Tema nuevo\n\nTexto.\n\n{titulo}")
    hitos = leer(HITOS)
    otra_tabla = "| Módulo | Tema |\n|---|---|\n| M1 | PRD |\n"

    assert buscar_problemas_del_resumen(con_tema) == []
    for commit, certeza in [("`aaaaaaa`", "Confirmado"), ("Sin empezar", "")]:
        con_modulo = agregar_modulo_ficticio(hitos, commit, certeza)
        assert buscar_problemas_de_los_hitos(f"{otra_tabla}\n{con_modulo}\n\n{otra_tabla}") == []
