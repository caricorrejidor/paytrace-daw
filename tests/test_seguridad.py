import difflib
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
WORKFLOW = ".github/workflows/seguridad.yml"
GITLEAKS = ".gitleaks.toml"
DEPENDABOT = ".github/dependabot.yml"
# SHA reemplaza a los 40 caracteres de cada acción, para poder actualizarlas sin tocar el test.
WORKFLOW_ESPERADO = r"""
name: Seguridad
on:
  pull_request:
  push:
    branches: [main]
  schedule:
    - cron: "17 6 * * 1"
permissions:
  contents: read
concurrency:
  group: seguridad-${{ github.event.pull_request.number || github.sha }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  secretos:
    name: Secretos
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    env:
      OPCIONES: --config .gitleaks.toml --redact --ignore-gitleaks-allow --no-banner --exit-code 7
      RECORRIDO: --all --full-history --remerge-diff --text
    steps:
      - uses: actions/checkout@SHA
        with:
          persist-credentials: false
          fetch-depth: 0
      - name: Descargar Gitleaks y comprobar su contenido
        run: |
          cd "$RUNNER_TEMP"
          curl -sSfL --retry 3 -o gitleaks.tar.gz https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz
          echo "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb  gitleaks.tar.gz" | sha256sum --check
          tar -xzf gitleaks.tar.gz gitleaks
      - name: Autoprueba de Gitleaks
        run: |
          repo="$(mktemp -d)"
          recibo=daw/tickets/FEAT-000/receipts/test-green-1.json
          conocida="$(grep -oE '[0-9a-f]{64}' .gitleaks.toml | head -n 1)"
          otra="$(echo prueba | sha256sum | cut -c 1-64)"
          token="ghp_$(echo prueba | sha256sum | cut -c 1-36)"
          git init --quiet "$repo"
          git -C "$repo" config user.name Prueba
          git -C "$repo" config user.email prueba@example.com
          probar() {
            mkdir -p "$repo/$(dirname "$2")"
            echo "$3" >> "$repo/$2"
            git -C "$repo" add .
            git -C "$repo" commit --quiet --message prueba
            codigo=0
            "$RUNNER_TEMP/gitleaks" git "$repo" $OPCIONES --log-opts="$RECORRIDO -1" || codigo=$?
            echo "$2: terminó con $codigo y se esperaba $1"
            if [ "$codigo" -ne "$1" ]; then exit 1; fi
          }
          probar 0 "$recibo" "  \"frontend/src/api.ts\": \"$conocida\","
          probar 7 app/config.json "  \"frontend/src/api.ts\": \"$conocida\","
          probar 7 "$recibo" "  \"frontend/src/api.ts\": \"$otra\","
          probar 7 "$recibo" "  \"api_key\": \"$otra\","
          probar 7 "$recibo" "  \"nota\": \"$token\","
          probar 7 "$recibo" "  \"frontend/src/api.ts\": \"$token\","
          probar 7 app/config.py "CLAVE = \"$token\""
          echo "app/oculto.py -diff" > "$repo/.gitattributes"
          probar 7 app/oculto.py "CLAVE = \"$token\""
          rama="$(git -C "$repo" commit-tree -p HEAD -m rama "HEAD^{tree}")"
          git -C "$repo" merge --quiet --no-ff --no-commit "$rama"
          probar 7 app/otro.py "CLAVE = \"$token\""
      - name: Buscar secretos en todo el historial
        run: |
          git log -p -U0 $RECORRIDO > /dev/null
          "$RUNNER_TEMP/gitleaks" git . $OPCIONES --log-opts="$RECORRIDO"
  codeql:
    name: ${{ matrix.nombre }}
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    permissions:
      contents: read
      security-events: write
    strategy:
      fail-fast: false
      matrix:
        include:
          - nombre: CodeQL (Python)
            lenguaje: python
          - nombre: CodeQL (JavaScript/TypeScript)
            lenguaje: javascript-typescript
    steps:
      - uses: actions/checkout@SHA
        with:
          persist-credentials: false
      - uses: github/codeql-action/init@SHA
        with:
          languages: ${{ matrix.lenguaje }}
          build-mode: none
      - uses: github/codeql-action/analyze@SHA
        with:
          category: "/language:${{ matrix.lenguaje }}"
"""  # noqa: E501
GITLEAKS_ESPERADO = r"""
title = "PayTrace"
[extend]
useDefault = true
[[rules]]
id = "generic-api-key"
[[rules.allowlists]]
condition = "AND"
regexTarget = "line"
paths = ['''^daw/tickets/(?:FEAT|FIX)-[0-9]{3}/receipts/test-(?:coverage|green-[0-9]+)\.json$''']
regexes = [
  '''^\s*"frontend/src/api\.ts": "7fd8c071fa4ca10287282b71cae3f0bd30f33e672da727ddec2ee052a15a4676",?\s*$''',
  '''^\s*"frontend/src/api\.ts": "571cad970c023e2397d81d72de34b1964bb680648c18abb21805fb3b21b6dc6b",?\s*$''',
  '''^\s*"frontend/src/api\.ts": "cdc3223bca7c179155843e938f59c1de85774cadf3b0ced317d59d3c1845c8ca",?\s*$''',
]
"""  # noqa: E501
ECOSISTEMAS = {"uv": "/", "npm": "/frontend", "github-actions": "/", "docker": "/"}
# El proyecto admite solo Python 3.12, y Node cambia de versión mayor junto con el CI.
VERSIONES_IGNORADAS = {
    "docker": """\
    ignore:
      - dependency-name: python
        update-types: ["version-update:semver-minor", "version-update:semver-major"]
      - dependency-name: node
        update-types: ["version-update:semver-major"]
"""
}
DEPENDABOT_ESPERADO = "version: 2\nupdates:\n" + "".join(
    f"""\
  - package-ecosystem: {ecosistema}
    directory: {carpeta}
    schedule:
      interval: weekly
    open-pull-requests-limit: 3
    cooldown:
      default-days: 7
    commit-message:
      prefix: "⬆️ chore(deps)"
    groups:
      menores-y-correcciones:
        patterns: ["*"]
        update-types: [minor, patch]
{VERSIONES_IGNORADAS.get(ecosistema, "")}"""
    for ecosistema, carpeta in ECOSISTEMAS.items()
)
ESPERADOS = {
    WORKFLOW: WORKFLOW_ESPERADO,
    GITLEAKS: GITLEAKS_ESPERADO,
    DEPENDABOT: DEPENDABOT_ESPERADO,
}


def leer(archivo: str) -> str:
    ruta = RAIZ / archivo
    assert ruta.is_file(), f"Falta {archivo}"
    return ruta.read_text(encoding="utf-8")


def buscar_problemas(archivo: str, contenido: str) -> list[str]:
    """Compara el archivo completo con el esperado, sin comentarios ni líneas vacías.

    Es la misma normalización que usa tests/test_ci.py.
    """
    texto = re.sub(r"[ \t]*(?:(?<=\s)|^)#.*$", "", contenido, flags=re.MULTILINE)
    texto = re.sub(r"(uses: \S+@)[0-9a-f]{40}$", r"\1SHA", texto, flags=re.MULTILINE)
    lineas = [linea for linea in texto.splitlines() if linea.strip()]
    esperadas = ESPERADOS[archivo].strip().splitlines()
    return list(difflib.unified_diff(esperadas, lineas, "esperado", archivo, lineterm="", n=0))


def comprobar_rechazo(original: str, reemplazo: str, archivo: str = WORKFLOW) -> None:
    """El archivo real es el esperado y la copia alterada no."""
    contenido = leer(archivo)
    assert buscar_problemas(archivo, contenido) == []
    assert original in contenido, f"{archivo} no contiene {original!r}"
    assert buscar_problemas(archivo, contenido.replace(original, reemplazo, 1)) != []


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("    name: Secretos\n", "    name: Secretos 2\n"),
        ("    name: Secretos\n", "    name: Secretos\n    continue-on-error: true\n"),
        ("    name: Secretos\n", "    name: Secretos\n    if: false\n"),
        ("nombre: CodeQL (Python)", "nombre: CodeQL"),
        ("            lenguaje: javascript-typescript\n", "            lenguaje: python\n"),
        ("  pull_request:\n", ""),
        ("  pull_request:\n", "  pull_request_target:\n"),
        ("    branches: [main]\n", "    branches: [otra]\n"),
        ('  schedule:\n    - cron: "17 6 * * 1"\n', ""),
    ],
)
def test_check_de_seguridad_faltante(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize(
    "accion",
    ["actions/checkout", "github/codeql-action/init", "github/codeql-action/analyze"],
)
@pytest.mark.parametrize("version", ["v4", "main", "536ab0c"])
def test_accion_de_seguridad_sin_sha_rechazada(accion: str, version: str) -> None:
    fijada = re.search(rf"{accion}@\S+", leer(WORKFLOW))
    assert fijada, f"El workflow no usa {accion}"

    comprobar_rechazo(fijada.group(), f"{accion}@{version}")


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("permissions:\n  contents: read\n", ""),
        ("permissions:\n  contents: read\n", "permissions: write-all\n"),
        ("      contents: read\n", "      contents: write\n"),
        ("security-events: write\n", "security-events: write\n      packages: write\n"),
        ("    env:\n", "    env:\n      CLAVE: ${{ secrets.CLAVE }}\n"),
        ("persist-credentials: false", "persist-credentials: true"),
    ],
)
def test_permiso_de_seguridad_no_autorizado(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        (" | sha256sum --check\n", "\n"),
        (" | sha256sum --check\n", " | sha256sum --check || true\n"),
        ('echo "551f6fc8', 'echo "00000000'),
        ("download/v8.30.1/", "download/v8.30.0/"),
    ],
)
def test_gitleaks_sin_huella_comprobada_rechazado(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("          fetch-depth: 0\n", ""),
        (" --redact", ""),
        (" --redact", " --redact=0"),
        (" --ignore-gitleaks-allow", ""),
        (" --exit-code 7", " --exit-code 0"),
        ("RECORRIDO: --all ", "RECORRIDO: "),
        (" --full-history", ""),
        (" --remerge-diff", ""),
        (" --text", ""),
        ("      - name: Autoprueba de Gitleaks\n", "      - if: false\n"),
        ('if [ "$codigo" -ne "$1" ]; then exit 1; fi', "true"),
        ('          probar 7 app/otro.py "CLAVE = \\"$token\\""\n', ""),
        ("          git log -p -U0 $RECORRIDO > /dev/null\n", ""),
        ('git . $OPCIONES --log-opts="$RECORRIDO"', 'git . $OPCIONES --log-opts="-1"'),
        ('--log-opts="$RECORRIDO"\n', '--log-opts="$RECORRIDO" || true\n'),
    ],
)
def test_busqueda_de_secretos_recortada_rechazada(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("useDefault = true", "useDefault = false"),
        ('id = "generic-api-key"\n', 'id = "github-pat"\n'),
        ('[[rules]]\nid = "generic-api-key"\n\n[[rules.allowlists]]', "[[allowlists]]"),
        ('condition = "AND"\n', ""),
        ('regexTarget = "line"\n', ""),
        ("test-(?:coverage|green-[0-9]+)", ".*"),
        ("paths = [", "paths = ['''^app/''', "),
        ("7fd8c071fa4ca10287282b71cae3f0bd30f33e672da727ddec2ee052a15a4676", "[0-9a-f]{64}"),
        ("regexes = [\n", "regexes = [\n  '''ghp_''',\n"),
    ],
)
def test_excepcion_de_gitleaks_amplia_rechazada(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo, GITLEAKS)
    assert not (RAIZ / ".gitleaksignore").exists(), ".gitleaksignore anularía avisos"


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        (
            "          build-mode: none\n",
            "          build-mode: none\n          config: |\n            paths-ignore: [.daw]\n",
        ),
        (
            "          build-mode: none\n",
            "          build-mode: none\n          config-file: .github/codeql.yml\n",
        ),
        ("  pull_request:\n", "  pull_request:\n    paths-ignore: [app/**]\n"),
    ],
)
def test_codigo_excluido_de_codeql_rechazado(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo)


@pytest.mark.parametrize(("ecosistema", "carpeta"), ECOSISTEMAS.items())
def test_ecosistema_de_dependabot_faltante(ecosistema: str, carpeta: str) -> None:
    entrada = f"  - package-ecosystem: {ecosistema}\n    directory: {carpeta}\n"

    comprobar_rechazo(entrada, entrada.replace(ecosistema, "bundler"), DEPENDABOT)
    comprobar_rechazo(entrada, entrada.replace(f": {carpeta}\n", ": /app\n"), DEPENDABOT)
    for ignoradas in filter(None, [VERSIONES_IGNORADAS.get(ecosistema)]):
        comprobar_rechazo(ignoradas, "", DEPENDABOT)
        for linea in ignoradas.splitlines(keepends=True):
            comprobar_rechazo(linea, "", DEPENDABOT)
        comprobar_rechazo('"version-update:semver-minor", ', "", DEPENDABOT)


@pytest.mark.parametrize(
    ("original", "reemplazo"),
    [
        ("interval: weekly", "interval: monthly"),
        ("    open-pull-requests-limit: 3\n", ""),
        ("open-pull-requests-limit: 3", "open-pull-requests-limit: 0"),
        ("    cooldown:\n      default-days: 7\n", ""),
        ("default-days: 7", "default-days: 1"),
        ("update-types: [minor, patch]", "update-types: [major, minor, patch]"),
    ],
)
def test_revision_de_dependabot_no_semanal_rechazada(original: str, reemplazo: str) -> None:
    comprobar_rechazo(original, reemplazo, DEPENDABOT)
