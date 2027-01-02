"""Comprueba los documentos del M7, los hitos, el README y la versión, sin usar la red.

Exige lo mínimo: se pueden agregar temas, módulos y enlaces sin cambiar estos tests.
"""

import json
import re
import tomllib
from pathlib import Path
from urllib.parse import unquote

import pytest

RAIZ = Path(__file__).resolve().parent.parent
APRENDIZAJES = RAIZ / "docs" / "aprendizajes-m7.md"
HITOS = RAIZ / "docs" / "hitos-del-curso.md"
README = RAIZ / "README.md"
WORKFLOWS = [RAIZ / ".github" / "workflows" / nombre for nombre in ("ci.yml", "seguridad.yml")]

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
L13 = "## L13 — Seguridad del repositorio"
CITAS_DE_L13 = ["Predicción de Carina", "Reflexión de Carina"]
PARTES_DE_L13 = [
    *CITAS_DE_L13,
    "Configuración",
    "Evidencia",
    "Limitaciones",
    "Borrador de mini-review técnico",
]
DATOS_DEL_BLOQUEO = [
    "| Secret Scanning | Desactivado | Activo |",
    "| Push Protection | Desactivada | Activa |",
    "GH013",
    "Push cannot contain secrets",
    "La rama no se creó",
]
TAGS_PUBLICADOS = ["curso-m7-base", "curso-m7"]
RELEASES = "https://github.com/caricorrejidor/paytrace-daw/releases/tag/"
CIERRE_DEL_M7 = "8f751a3"
MEJORAS = RAIZ / "docs" / "mejoras-futuras.md"
RIESGO_DE_DAW = ["DAW_GITHUB_TOKEN", "DAW_AZURE_TOKEN", "Riesgo medio", "sin corregir"]
DOCKER = "## Iniciar con Docker"
PASOS_DE_DOCKER = {
    "instalar": "https://docs.docker.com/get-started/get-docker/",
    "iniciar": "docker compose up --build",
    "abrir": "http://127.0.0.1:8000",
    "detener": "docker compose down",
}
CONTROLES = "## Controles de cada Pull Request"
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
    resumen = leer_seccion(texto, RESUMEN)
    if not resumen:
        return ["Falta el resumen integrador"]

    temas = {}
    for seccion in re.split(r"^### ", resumen, flags=re.MULTILINE)[1:]:
        titulo, _, contenido = seccion.partition("\n")
        temas[re.sub(r"^\d+\. ", "", titulo.strip())] = contenido
    return [f"Falta el tema {tema!r}" for tema in TEMAS if tema not in temas] + [
        f"El tema {tema!r} no enlaza su evidencia"
        for tema in TEMAS
        if tema in temas and not ENLACE.search(temas[tema])
    ]


def leer_seccion(texto: str, titulo: str) -> str:
    """El contenido hasta el próximo título del mismo nivel, o vacío si la sección no existe."""
    _, _, resto = texto.partition(f"{titulo}\n")
    return re.split(r"^## ", resto, maxsplit=1, flags=re.MULTILINE)[0]


def leer_parte(seccion: str, parte: str) -> str:
    """El contenido de una parte, desde su título en negrita hasta el siguiente."""
    encontrada = re.search(
        rf"^\*\*{parte}.*\n((?:(?!\*\*).*\n)*)", seccion, flags=re.MULTILINE
    )
    return encontrada[1].strip() if encontrada else ""


def buscar_problemas_de_l13(texto: str) -> list[str]:
    """Cada parte debe tener contenido. Las de Carina, además, una cita que no esté pendiente."""
    seccion = leer_seccion(texto, L13)
    partes = {parte: leer_parte(seccion, parte) for parte in PARTES_DE_L13}
    return [
        f"Falta en L13: {parte}"
        for parte, contenido in partes.items()
        if not contenido or (parte in CITAS_DE_L13 and not re.match(r"> (?!Pendiente)", contenido))
    ]


def buscar_problemas_del_bloqueo(texto: str) -> list[str]:
    seccion = leer_seccion(texto, L13)
    problemas = [f"Falta en L13: {dato}" for dato in DATOS_DEL_BLOQUEO if dato not in seccion]
    if re.search(r"ghp_[A-Za-z0-9]{36}", texto):
        problemas.append("Hay un token visible")
    return problemas


def buscar_problemas_de_los_tags(texto: str) -> list[str]:
    estados = {celdas[0]: celdas[-1] for celdas in map(leer_celdas, texto.splitlines()) if celdas}
    problemas = []
    for tag in TAGS_PUBLICADOS:
        estado = estados.get(f"`{tag}`", "")
        if not estado.startswith("Publicado"):
            problemas.append(f"{tag} no figura publicado")
        if f"{RELEASES}{tag}" not in ENLACE.findall(estado):
            problemas.append(f"{tag} no enlaza su release")
    return problemas


def buscar_problemas_del_m7(texto: str) -> list[str]:
    """El M7 debe figurar confirmado, sin aclaraciones, y con su cierre como único commit."""
    filas = [hito for hito in leer_hitos(texto) if hito["Módulo"] == "M7"]
    fila = filas[0] if filas else {}
    commits = {sha[:7] for sha in re.findall(r"\b[0-9a-f]{7,40}\b", fila.get("Commit", ""))}
    problemas = [] if commits == {CIERRE_DEL_M7} else [f"El M7 no cierra en {CIERRE_DEL_M7}"]
    if fila.get("Certeza") != "Confirmado":
        problemas.append("El M7 no figura confirmado")
    return problemas


def buscar_problemas_del_riesgo(texto: str) -> list[str]:
    """Todo el riesgo debe estar en una misma fila de las mejoras pendientes.

    Este control se quita cuando DAW oculte cualquier credencial.
    """
    filas = [linea for linea in texto.splitlines() if leer_celdas(linea)]
    completas = [fila for fila in filas if all(dato in fila for dato in RIESGO_DE_DAW)]
    return [] if completas else ["Falta el riesgo de ocultamiento de DAW"]


def buscar_pasos_de_docker_faltantes(texto: str) -> list[str]:
    seccion = leer_seccion(texto, DOCKER)
    return [f"Falta {paso}" for paso, dato in PASOS_DE_DOCKER.items() if dato not in seccion]


def leer_versiones() -> dict[str, str]:
    """La versión de PayTrace en cada archivo que la declara."""
    lock_del_servidor = tomllib.loads(leer(RAIZ / "uv.lock"))
    lock_de_la_pantalla = json.loads(leer(RAIZ / "frontend" / "package-lock.json"))
    return {
        "pyproject.toml": tomllib.loads(leer(RAIZ / "pyproject.toml"))["project"]["version"],
        "uv.lock": next(
            paquete["version"]
            for paquete in lock_del_servidor["package"]
            if paquete["name"] == "paytrace"
        ),
        "package.json": json.loads(leer(RAIZ / "frontend" / "package.json"))["version"],
        "package-lock.json": lock_de_la_pantalla["version"],
        "package-lock.json, raíz": lock_de_la_pantalla["packages"][""]["version"],
    }


def buscar_versiones_distintas(versiones: dict[str, str], hitos: str) -> list[str]:
    """Todas deben ser la de pyproject.toml, y el índice de hitos debe nombrarla.

    El índice puede reservar versiones posteriores.
    """
    esperada = versiones["pyproject.toml"]
    problemas = [f"{lugar}: {valor}" for lugar, valor in versiones.items() if valor != esperada]
    if f"\n| `v{esperada}` | Producto |" not in hitos:
        problemas.append(f"Los hitos no nombran v{esperada}")
    return problemas


def leer_checks() -> list[str]:
    """Los nombres de los checks en los workflows, también los que están en una matriz."""
    texto = "\n".join(leer(workflow) for workflow in WORKFLOWS)
    nombres = re.findall(r"^(?:    name|          - nombre): (.+)$", texto, flags=re.MULTILINE)
    return [nombre for nombre in nombres if "${{" not in nombre]


def buscar_checks_faltantes(readme: str) -> list[str]:
    filas = [leer_celdas(linea) for linea in leer_seccion(readme, CONTROLES).splitlines()]
    nombrados = [celdas[0] for celdas in filas if celdas]
    return [f"Falta el check {check!r}" for check in leer_checks() if check not in nombrados]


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


@pytest.mark.parametrize("parte", PARTES_DE_L13)
def test_seccion_l13_incompleta_rechazada(parte: str) -> None:
    aprendizajes = leer(APRENDIZAJES)
    assert buscar_problemas_de_l13(aprendizajes) == []

    seccion = leer_seccion(aprendizajes, L13)
    for original in (f"**{parte}", leer_parte(seccion, parte)):
        incompleta = reemplazar(aprendizajes, seccion, reemplazar(seccion, original, "**Otra"))
        assert buscar_problemas_de_l13(incompleta) == [f"Falta en L13: {parte}"]


@pytest.mark.parametrize("tag", TAGS_PUBLICADOS)
def test_tag_publicado_sin_release_rechazado(tag: str) -> None:
    hitos = leer(HITOS)
    assert buscar_problemas_de_los_tags(hitos) == []

    fila = next(linea for linea in hitos.splitlines() if linea.startswith(f"| `{tag}` |"))
    for original, nuevo, problema in [
        ("Publicado", "Reservado. Todavía no existe", "no figura publicado"),
        (f"{RELEASES}{tag})", f"{RELEASES}v0.1.0)", "no enlaza su release"),
    ]:
        alterado = reemplazar(hitos, fila, reemplazar(fila, original, nuevo))
        assert buscar_problemas_de_los_tags(alterado) == [f"{tag} {problema}"]


def test_m7_incompleto_rechazado() -> None:
    hitos = leer(HITOS)
    assert buscar_problemas_del_m7(hitos) == []

    fila = next(linea for linea in hitos.splitlines() if linea.startswith("| M7 |"))
    for original, nuevo, problema in [
        ("| Confirmado |", "| Confirmado. Falta L13 |", "El M7 no figura confirmado"),
        ("[`8f751a3`]", "`a24cddc` o [`8f751a3`]", "El M7 no cierra en 8f751a3"),
    ]:
        alterado = reemplazar(hitos, fila, reemplazar(fila, original, nuevo))
        assert buscar_problemas_del_m7(alterado) == [problema]


def test_riesgo_pendiente_faltante_rechazado() -> None:
    mejoras = leer(MEJORAS)
    assert buscar_problemas_del_riesgo(mejoras) == []

    for dato in RIESGO_DE_DAW:
        sin_dato = mejoras.replace(dato, "")
        assert buscar_problemas_del_riesgo(sin_dato) == ["Falta el riesgo de ocultamiento de DAW"]


def test_paso_de_docker_faltante_en_el_readme() -> None:
    readme = leer(README)
    assert buscar_pasos_de_docker_faltantes(readme) == []

    seccion = leer_seccion(readme, DOCKER)
    for paso, dato in PASOS_DE_DOCKER.items():
        sin_paso = reemplazar(readme, seccion, seccion.replace(dato, ""))
        assert buscar_pasos_de_docker_faltantes(sin_paso) == [f"Falta {paso}"]


def test_version_distinta_rechazada() -> None:
    hitos = leer(HITOS)
    versiones = leer_versiones()
    assert buscar_versiones_distintas(versiones, hitos) == []

    for lugar in versiones.keys() - {"pyproject.toml"}:
        otra = versiones | {lugar: "0.0.1"}
        assert buscar_versiones_distintas(otra, hitos) == [f"{lugar}: 0.0.1"]

    # Si solo cambia pyproject.toml, los demás quedan distintos.
    adelantada = versiones | {"pyproject.toml": "99.0.0"}
    assert len(buscar_versiones_distintas(adelantada, hitos)) == len(versiones)

    sin_fila = dict.fromkeys(versiones, "99.0.0")
    assert buscar_versiones_distintas(sin_fila, hitos) == ["Los hitos no nombran v99.0.0"]
    reservada = f"{hitos}\n| `v99.0.0` | Producto | Otra | Reservado. Todavía no existe |\n"
    assert buscar_versiones_distintas(versiones, reservada) == []


def test_evidencia_de_bloqueo_faltante_rechazada() -> None:
    aprendizajes = leer(APRENDIZAJES)
    assert buscar_problemas_del_bloqueo(aprendizajes) == []

    for dato in DATOS_DEL_BLOQUEO:
        sin_dato = aprendizajes.replace(dato, "")
        assert buscar_problemas_del_bloqueo(sin_dato) == [f"Falta en L13: {dato}"]
    # El token de ejemplo se arma al correr, para no escribirlo en el repositorio.
    con_token = f"{aprendizajes}\n{'ghp_' + 'a1B2' * 9}\n"
    assert buscar_problemas_del_bloqueo(con_token) == ["Hay un token visible"]


def test_check_obligatorio_faltante_en_el_readme() -> None:
    readme = leer(README)
    checks = leer_checks()
    assert len(checks) == 9
    assert buscar_checks_faltantes(readme) == []

    for check in checks:
        sin_check = reemplazar(readme, f"| {check} |", "| Otro |")
        assert buscar_checks_faltantes(sin_check) == [f"Falta el check {check!r}"]


@pytest.mark.parametrize("parte", CITAS_DE_L13)
@pytest.mark.parametrize("cita", ["> Pendiente de Carina.", "Un texto sin citar."])
def test_cita_de_carina_invalida_rechazada(parte: str, cita: str) -> None:
    aprendizajes = leer(APRENDIZAJES)
    seccion = leer_seccion(aprendizajes, L13)
    sin_cita = reemplazar(seccion, leer_parte(seccion, parte), cita)

    assert buscar_problemas_de_l13(reemplazar(aprendizajes, seccion, sin_cita)) == [
        f"Falta en L13: {parte}"
    ]
