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

## Operaciones para probar

| ID | Estado | Qué muestra al pedir el diagnóstico |
|---|---|---|
| OP-0001 | Fallida | Fondos insuficientes |
| OP-0002 | OK | Aviso: no hay un fallo para investigar |
| OP-0003 | Fallida | No concluyente, por evidencia contradictoria |
| OP-0004 | Fallida | No concluyente, sin evento clave |
| OP-0005 | Fallida | Aviso: caso no cubierto en esta versión |

## Tests

Servidor y diagnóstico:

```bash
uv run pytest
```

Pantalla. Si todavía no iniciaste la aplicación, instalá antes las dependencias con el primer comando:

```bash
npm --prefix frontend ci --ignore-scripts
npm --prefix frontend test
```

Los dos muestran la cobertura.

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
docs/       Decisiones, especificaciones y reportes
openspec/   Requisitos de cada cambio
```

## Tipografías

La pantalla usa IBM Plex Sans y Mono, con licencia SIL Open Font License 1.1. Los archivos y sus
licencias están en `frontend/src/fuentes/`.
