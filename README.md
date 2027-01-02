# PayTrace

PayTrace ayuda a analistas de pagos a investigar transferencias. Consultás una operación por su ID,
ves su trace en orden cronológico y pedís un diagnóstico que cita los eventos que lo prueban.

**Todos los datos son simulados.** No hay personas ni operaciones reales, y la aplicación no se
conecta a bancos ni a proveedores.

## Descargar

```bash
git clone https://github.com/caricorrejidor/paytrace-daw.git
cd paytrace-daw
```

Esa carpeta es la raíz del proyecto. Hay dos formas de iniciar PayTrace: [con Node.js y uv](#iniciar) o
[con Docker](#iniciar-con-docker).

## Requisitos previos

Para iniciar con Docker alcanza con Docker e internet la primera vez. Para iniciar con Node.js y uv, o para
correr los tests, necesitás:

- [uv](https://docs.astral.sh/uv/). Si no tenés Python 3.12, uv lo descarga.
- [Node.js](https://nodejs.org/) 22 (desde 22.22.2), 24 (desde 24.15) o 26 en adelante. Incluye npm.
- Internet la primera vez, para descargar las dependencias.

## Iniciar

Desde la raíz del proyecto:

```bash
npm --prefix frontend start
```

El comando instala las dependencias, compila la pantalla e inicia el servidor. Cuando la terminal
muestre `Uvicorn running on http://127.0.0.1:8000`, abrí <http://127.0.0.1:8000>.

Para detener la aplicación, presioná `Ctrl+C` en esa terminal.

## Iniciar con Docker

1. Instalá [Docker](https://docs.docker.com/get-started/get-docker/) e inicialo. Si usás una terminal de WSL,
   activá también la integración de Docker Desktop con tu distribución.
2. Desde la raíz del proyecto, construí la imagen e iniciá PayTrace:

   ```bash
   docker compose up --build
   ```

   La primera vez tarda unos minutos.
3. Cuando la terminal muestre `Uvicorn running on`, abrí <http://127.0.0.1:8000>. La terminal muestra otra
   dirección, `0.0.0.0`, que es la interna del contenedor. Solo se puede abrir desde tu equipo.
4. Para ver el estado, corré `docker compose ps` en otra terminal. Cuando PayTrace responde, dice `healthy`.
5. Para detenerlo, presioná `Ctrl+C`. Después, borrá el contenedor:

   ```bash
   docker compose down
   ```

La imagen se prueba en `linux/amd64`. En un equipo ARM, como una Mac con chip de Apple, no se probó.

## Bandeja de investigación

La lista muestra la fecha de inicio, el último evento, los códigos de motivo del recorrido y el estado
de cada operación. Podés filtrarla por estado y por código, y ordenarla por fecha de inicio o por ID.
Los filtros se conservan al volver de una operación, y la búsqueda por ID encuentra también las que
ellos ocultan.

Un código de motivo es un dato del trace, no la causa: la causa aparece al pedir el diagnóstico.

## Operaciones para probar

| ID | Estado | Qué muestra al pedir el diagnóstico |
|---|---|---|
| OP-0001 | Fallida | Fondos insuficientes |
| OP-0002 | OK | Aviso: no hay un fallo para investigar |
| OP-0003 | Fallida | No concluyente, por evidencia contradictoria |
| OP-0004 | Fallida | No concluyente, sin evento clave |
| OP-0005 | Fallida | Aviso: caso no cubierto en esta versión |

## Tests

Si todavía no iniciaste la aplicación, instalá antes las dependencias de la pantalla:

```bash
npm --prefix frontend ci --ignore-scripts
```

Este comando corre los tests del servidor y de la pantalla, y muestra la cobertura de cada parte:

```bash
uv run --locked python scripts/pruebas.py
```

Termina con error si falla un test o si la cobertura de una de las partes es menor al 80 %. El reporte
conjunto queda en `coverage/lcov.info`.

Para correr una sola parte, agregá `--parte servidor` o `--parte pantalla`.

## Controles de cada Pull Request

GitHub Actions está configurado para ejecutar nueve controles en cada Pull Request y en cada
actualización de `main`.

Seis están en `.github/workflows/ci.yml`. Podés correr los mismos en tu equipo, desde la raíz del
proyecto y con las dependencias de la pantalla instaladas:

| Control | Comando |
|---|---|
| Tests y cobertura del servidor | `uv run --locked python scripts/pruebas.py --parte servidor` |
| Tests y cobertura de la pantalla | `npm --prefix frontend test` |
| Estilo | `uv run --locked ruff check .` y `npm --prefix frontend run lint` |
| Tipos | `npm --prefix frontend run typecheck` |
| Compilación | `npm --prefix frontend run build` |
| Contenedor | `python3 scripts/probar_contenedor.py` |

El control "Contenedor" necesita Docker iniciado y el puerto 8000 libre. Construye la imagen, la inicia y
comprueba cómo funciona, sus permisos y su contenido. Después borra el contenedor y conserva la imagen.

Los otros tres son de seguridad y corren en GitHub, también una vez por semana. Están en
`.github/workflows/seguridad.yml`:

| Control | Qué hace |
|---|---|
| Secretos | Busca credenciales en todo el historial con Gitleaks |
| CodeQL (Python) | Busca vulnerabilidades en el código de Python |
| CodeQL (JavaScript/TypeScript) | Busca vulnerabilidades en el código de la pantalla |

## Problemas frecuentes

- **`address already in use`:** otro programa usa el puerto 8000. Puede ser otra copia de PayTrace;
  detenela y volvé a iniciar. Con Docker, el mensaje puede ser `port is already allocated`.
- **`Cannot connect to the Docker daemon`:** Docker no está iniciado. Abrí Docker Desktop y esperá a que
  termine de iniciar. En Linux sin Docker Desktop, corré `sudo systemctl start docker`.
- **Docker muestra una versión anterior de PayTrace:** iniciá con `docker compose up --build`, que vuelve a
  construir la imagen.
- **`Unsupported engine` o errores al compilar:** revisá la versión con `node --version` y
  comparala con los requisitos previos.
- **Errores de red al iniciar:** la primera vez hace falta internet. Después se usan las copias
  guardadas de las dependencias, mientras no las borres.
- **La página da 404:** la pantalla no está compilada. Iniciá con `npm --prefix frontend start` y no con `uvicorn`
  directamente.

## Estructura

```
app/        API, diagnóstico, dominio y datos simulados (Python)
frontend/   Pantalla (React, TypeScript y Vite)
tests/      Tests de Python
scripts/    Comando que corre todos los tests y prueba del contenedor
.github/    Controles de cada Pull Request y publicación manual de la imagen
docs/       Decisiones, especificaciones y reportes
openspec/   Requisitos de cada cambio
```

## Licencia

El código propio de PayTrace tiene [licencia MIT](LICENSE). Los componentes de terceros conservan las suyas, que
están en [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Tipografías

La pantalla usa IBM Plex Sans y Mono, con licencia SIL Open Font License 1.1. Los archivos y sus
licencias están en `frontend/src/fuentes/`.
