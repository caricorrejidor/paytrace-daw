# PayTrace

PayTrace ayuda a analistas de pagos a investigar transferencias. Consultás una operación por su ID,
ves su trace en orden cronológico y pedís un diagnóstico que cita los eventos que lo prueban.

**Todos los datos son simulados.** No hay personas ni operaciones reales, y la aplicación no se
conecta a bancos ni a proveedores.

## Requisitos previos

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
  detenela y volvé a iniciar.
- **`Unsupported engine` o errores al compilar:** revisá la versión con `node --version` y
  comparala con los requisitos previos.
- **Errores de red al iniciar:** la primera vez hace falta internet. Después se usan las copias
  guardadas de las dependencias, mientras no las borres.
- **La página da 404:** la pantalla no está compilada. Iniciá con el comando de este README y no con
  `uvicorn` directamente.

## Estructura

```
app/        API, diagnóstico, dominio y datos simulados (Python)
frontend/   Pantalla (React, TypeScript y Vite)
tests/      Tests de Python
scripts/    Comando que corre todos los tests
.github/    Controles de cada Pull Request
docs/       Decisiones, especificaciones y reportes
openspec/   Requisitos de cada cambio
```

## Tipografías

La pantalla usa IBM Plex Sans y Mono, con licencia SIL Open Font License 1.1. Los archivos y sus
licencias están en `frontend/src/fuentes/`.
