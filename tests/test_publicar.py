"""Prueba la publicación sin red: corre los pasos reales con programas falsos en el PATH."""

import difflib
import os
import re
import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
WORKFLOW = RAIZ / ".github" / "workflows" / "publicar.yml"
VERSION = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
TOKEN = "token-ficticio"
PASE = "pase-ficticio"
# SHA reemplaza a los 40 caracteres de cada acción, para poder actualizarlas sin tocar el test.
ESPERADO = r"""
name: Publicar
on:
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: publicar
  cancel-in-progress: false
defaults:
  run:
    shell: bash
jobs:
  imagen:
    name: Publicar la imagen
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@SHA
        with:
          persist-credentials: false
      - name: Comprobar el tag
        run: |
          version="$(python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])')"
          numero='(0|[1-9][0-9]*)'
          if [[ "$GITHUB_REF_TYPE" != tag || ! "$GITHUB_REF_NAME" =~ ^v$numero\.$numero\.$numero$ ]]; then
            echo "::error::Elegí un tag con formato vX.Y.Z."
            exit 1
          fi
          if [[ "$GITHUB_REF_NAME" != "v$version" ]]; then
            echo "::error::El tag no coincide con la versión del proyecto."
            exit 1
          fi
      - name: Construir y probar el contenedor
        run: python3 scripts/probar_contenedor.py
      - name: Iniciar sesión en GHCR
        env:
          TOKEN: ${{ github.token }}
        run: printf '%s' "$TOKEN" | docker login ghcr.io -u "$GITHUB_ACTOR" --password-stdin
      - name: Comprobar que la versión está libre
        env:
          TOKEN: ${{ github.token }}
        run: |
          nombre="${GITHUB_REPOSITORY_OWNER,,}/paytrace"
          indices="application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json"
          imagenes="application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"
          consultar() {
            printf 'header = "Authorization: Bearer %s"\n' "$pase" |
              curl --silent --show-error --max-time 30 --output /dev/null --write-out '%{http_code}' \
                --header "Accept: $indices, $imagenes" --config - "https://ghcr.io/v2/$nombre/$1" ||
              echo " sin respuesta"
          }
          if ! pase="$(printf 'user = "%s:%s"\n' "$GITHUB_ACTOR" "$TOKEN" |
            curl --silent --show-error --fail --max-time 30 --config - \
              "https://ghcr.io/token?service=ghcr.io&scope=repository:$nombre:pull" |
            python3 -c 'import json, sys; print(json.load(sys.stdin)["token"])')"; then
            echo "::error::No se pudo obtener el permiso para consultar GHCR."
            exit 1
          fi
          paquete="$(consultar tags/list)"
          if [[ "$paquete" != 200 ]]; then
            echo "::error::El paquete no existe o no se pudo consultar (respuesta: $paquete)."
            exit 1
          fi
          version="$(consultar "manifests/${GITHUB_REF_NAME#v}")"
          if [[ "$version" == 200 ]]; then
            echo "::error::Esa versión ya existe. No se reemplaza."
            exit 1
          fi
          if [[ "$version" != 404 ]]; then
            echo "::error::No se pudo comprobar si la versión existe (respuesta: $version)."
            exit 1
          fi
      - name: Publicar la imagen probada
        run: |
          imagen="ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/paytrace:${GITHUB_REF_NAME#v}"
          docker tag paytrace:local "$imagen"
          docker push "$imagen"
"""  # noqa: E501
# Anota sus argumentos y su entrada. Responde según la dirección, que es el último argumento.
CURL_FALSO = """\
#!/bin/bash
printf '%s\\n' "$@" >> "$REGISTRO/argumentos"
cat >> "$REGISTRO/entrada"
case "${@: -1}" in
  https://ghcr.io/token\\?*) printf '%s' "$RESPUESTA_TOKEN"; exit "$SALIDA_TOKEN" ;;
  https://ghcr.io/v2/dueno-ficticio/paytrace/tags/list) codigo="$CODIGO_PAQUETE" ;;
  https://ghcr.io/v2/dueno-ficticio/paytrace/manifests/"$VERSION") codigo="$CODIGO_VERSION" ;;
  *) exit 99 ;;
esac
printf '%s' "$codigo"
if [ "$codigo" = 000 ]; then exit 7; fi
"""
DOCKER_FALSO = """\
#!/bin/bash
printf '%s\\n' "$*" >> "$REGISTRO/comandos"
if [ "$1" = login ]; then cat >> "$REGISTRO/entrada"; fi
"""


def leer_workflow() -> str:
    assert WORKFLOW.is_file(), "Falta .github/workflows/publicar.yml"
    return WORKFLOW.read_text(encoding="utf-8")


def leer_paso(nombre: str) -> str:
    """El script de un paso, tal como está en el workflow."""
    inicio = re.escape(f"      - name: {nombre}\n")
    paso = re.search(rf"^{inicio}((?:        .*\n|\n)*)", leer_workflow(), re.MULTILINE)
    assert paso, f"Falta el paso {nombre!r}"
    _, _, script = paso[1].partition("        run: ")
    assert script
    return textwrap.dedent(script.removeprefix("|\n"))


def correr_paso(nombre: str, carpeta: Path, **entorno: str) -> subprocess.CompletedProcess[str]:
    """Corre un paso con las opciones de `shell: bash` en GitHub y sin los programas reales."""
    for programa, contenido in {"curl": CURL_FALSO, "docker": DOCKER_FALSO}.items():
        (carpeta / programa).write_text(contenido, encoding="utf-8")
        (carpeta / programa).chmod(0o755)
    script = carpeta / "paso.sh"
    script.write_text(leer_paso(nombre), encoding="utf-8")
    variables = {
        "PATH": f"{carpeta}{os.pathsep}{Path(sys.executable).parent}{os.pathsep}/usr/bin:/bin",
        "GITHUB_REF_TYPE": "tag",
        "GITHUB_REF_NAME": f"v{VERSION}",
        "GITHUB_REPOSITORY_OWNER": "Dueno-Ficticio",
        "GITHUB_ACTOR": "actor",
        "REGISTRO": str(carpeta),
        "VERSION": VERSION,
        "RESPUESTA_TOKEN": f'{{"token": "{PASE}"}}',
        "SALIDA_TOKEN": "0",
        "CODIGO_PAQUETE": "200",
        "CODIGO_VERSION": "404",
        "TOKEN": TOKEN,
    }
    resultado = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", str(script)],
        cwd=RAIZ,
        env=variables | entorno,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    # Ningún paso escribe las credenciales en el registro ni en una línea de comandos.
    visibles = [resultado.stdout, resultado.stderr]
    visibles += [ruta.read_text() for ruta in (carpeta / "argumentos", carpeta / "comandos")
                 if ruta.exists()]
    for secreto in (TOKEN, PASE):
        assert all(secreto not in texto for texto in visibles)
    return resultado


def buscar_problemas(workflow: str) -> list[str]:
    """Compara el workflow completo con el esperado, como tests/test_ci.py."""
    texto = re.sub(r"[ \t]*(?:(?<=\s)|^)#.*$", "", workflow, flags=re.MULTILINE)
    texto = re.sub(r"(uses: \S+@)[0-9a-f]{40}$", r"\1SHA", texto, flags=re.MULTILINE)
    lineas = [linea for linea in texto.splitlines() if linea.strip()]
    esperadas = ESPERADO.strip().splitlines()
    return list(difflib.unified_diff(esperadas, lineas, "esperado", "workflow", lineterm="", n=0))


def test_etiqueta_valida_aceptada(tmp_path: Path) -> None:
    tag = correr_paso("Comprobar el tag", tmp_path)
    assert tag.returncode == 0, tag.stdout + tag.stderr

    # El tag decide la única imagen que se publica.
    sesion = correr_paso("Iniciar sesión en GHCR", tmp_path)
    assert sesion.returncode == 0, sesion.stderr
    assert (tmp_path / "entrada").read_text() == TOKEN
    publicacion = correr_paso("Publicar la imagen probada", tmp_path)
    assert publicacion.returncode == 0, publicacion.stderr
    imagen = f"ghcr.io/dueno-ficticio/paytrace:{VERSION}"
    assert (tmp_path / "comandos").read_text().splitlines() == [
        "login ghcr.io -u actor --password-stdin",
        f"tag paytrace:local {imagen}",
        f"push {imagen}",
    ]


@pytest.mark.parametrize(
    ("tipo", "nombre"),
    [
        ("branch", "main"),
        ("branch", f"v{VERSION}"),
        ("tag", "curso-m7"),
        ("tag", VERSION),
        ("tag", f"v{VERSION}-rc1"),
        ("tag", f"xv{VERSION}"),
        ("tag", f"v{VERSION}\nv{VERSION}"),
        ("tag", f"v0{VERSION}"),
        ("tag", "v9.9.9"),
        ("tag", f"v{VERSION.replace('.', 'x')}"),
        ("tag", ""),
        ("", f"v{VERSION}"),
        ("tag", "$(touch intruso)"),
    ],
)
def test_etiqueta_invalida_rechazada(tipo: str, nombre: str, tmp_path: Path) -> None:
    resultado = correr_paso(
        "Comprobar el tag", tmp_path, GITHUB_REF_TYPE=tipo, GITHUB_REF_NAME=nombre
    )

    assert resultado.returncode == 1
    assert "::error::" in resultado.stdout
    assert not (RAIZ / "intruso").exists()


def test_version_ya_publicada_rechazada(tmp_path: Path) -> None:
    libre = correr_paso("Comprobar que la versión está libre", tmp_path)
    assert libre.returncode == 0, libre.stdout + libre.stderr
    entrada = (tmp_path / "entrada").read_text().splitlines()
    autorizacion = f'header = "Authorization: Bearer {PASE}"'
    assert entrada == [f'user = "actor:{TOKEN}"', autorizacion, autorizacion]
    # Sin estos formatos, GHCR responde 404 aunque la versión exista.
    argumentos = (tmp_path / "argumentos").read_text()
    for formato in ("oci.image.index.v1", "oci.image.manifest.v1", "manifest.list.v2"):
        assert argumentos.count(f"{formato}+json") == 2

    publicada = correr_paso("Comprobar que la versión está libre", tmp_path, CODIGO_VERSION="200")
    assert publicada.returncode == 1
    assert "ya existe" in publicada.stdout


@pytest.mark.parametrize(
    ("entorno", "aviso"),
    [
        *(
            ({"CODIGO_PAQUETE": codigo}, "El paquete no existe o no se pudo consultar")
            for codigo in ("404", "401", "403", "429", "500", "000", "")
        ),
        *(
            ({"CODIGO_VERSION": codigo}, "No se pudo comprobar si la versión existe")
            for codigo in ("401", "403", "429", "500", "307", "000", "")
        ),
        ({"SALIDA_TOKEN": "22", "RESPUESTA_TOKEN": ""}, "No se pudo obtener el permiso"),
        ({"SALIDA_TOKEN": "22"}, "No se pudo obtener el permiso"),
        ({"RESPUESTA_TOKEN": "{}"}, "No se pudo obtener el permiso"),
        ({"RESPUESTA_TOKEN": "<html>"}, "No se pudo obtener el permiso"),
    ],
)
def test_consulta_fallida_rechazada(
    entorno: dict[str, str], aviso: str, tmp_path: Path
) -> None:
    resultado = correr_paso("Comprobar que la versión está libre", tmp_path, **entorno)

    assert resultado.returncode == 1
    assert aviso in resultado.stdout


PRUEBA_PREVIA = (
    "      - name: Construir y probar el contenedor\n"
    "        run: python3 scripts/probar_contenedor.py\n"
)


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("  workflow_dispatch:\n", "  workflow_dispatch:\n  push:\n    tags: ['v*']\n"),
        ("  workflow_dispatch:\n", "  workflow_dispatch:\n    inputs:\n      tag:\n"),
        ("  workflow_dispatch:\n", "  pull_request_target:\n"),
        ("  contents: read\n", "  contents: write\n"),
        ("  contents: read\n", "  contents: read\n  packages: write\n"),
        ("      packages: write\n", "      packages: write\n      id-token: write\n"),
        ("      packages: write\n", ""),
        ("TOKEN: ${{ github.token }}", "TOKEN: ${{ secrets.CLAVE }}"),
        ("persist-credentials: false", "persist-credentials: true"),
        ("cancel-in-progress: false", "cancel-in-progress: true"),
        ("timeout-minutes: 15", "timeout-minutes: 60"),
        ("ubuntu-24.04", "propio"),
        (PRUEBA_PREVIA, ""),
        ("scripts/probar_contenedor.py\n", "scripts/probar_contenedor.py || true\n"),
        (" --password-stdin", ' -p "$TOKEN"'),
        ('          docker push "$imagen"\n', "          docker push --all-tags paytrace\n"),
        ('"$GITHUB_REF_NAME" != "v$version"', '"${{ github.ref_name }}" != "v$version"'),
    ],
)
def test_publicacion_alterada_rechazada(original: str, reemplazo: str) -> None:
    workflow = leer_workflow()
    assert buscar_problemas(workflow) == []
    assert original in workflow
    assert buscar_problemas(workflow.replace(original, reemplazo, 1)) != []


@pytest.mark.parametrize("version", ["v7", "main", "3d3c42e"])
def test_accion_de_publicacion_sin_sha_rechazada(version: str) -> None:
    workflow = leer_workflow()
    alterado = re.sub(r"(actions/checkout@)\S+", rf"\g<1>{version}", workflow)

    assert buscar_problemas(workflow) == []
    assert buscar_problemas(alterado) != []
