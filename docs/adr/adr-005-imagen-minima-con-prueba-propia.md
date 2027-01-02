# ADR-005: Imagen mínima de Docker con prueba propia

| Field | Value |
|-------|-------|
| Date | 2027-01-02 |
| Ticket | FEAT-006 |
| Status | Accepted |

## Context
Había que distribuir PayTrace sin pedir Python, `uv` ni Node en el equipo, y comprobar en cada cambio que la
imagen funciona, corre sin privilegios y no lleva archivos privados.

## Options considered

### Option 1: Imagen `slim` por etapas y un script de Python que la prueba
- **Pros:** es la misma base Debian que usa el CI; las herramientas de compilación quedan afuera; el mismo comando sirve en GitHub y en el equipo; el script tiene sus propios tests.
- **Cons:** la imagen final conserva programas de Debian que PayTrace no usa, y el script es código propio para mantener.

### Option 2: Imagen Alpine o sin sistema operativo (`distroless`)
- **Pros:** es más chica y tiene menos programas.
- **Cons:** Alpine usa otra biblioteca de C que el resto del proyecto, y `distroless` no ofrece una imagen oficial de Python 3.12.

### Option 3: Pruebas escritas dentro del workflow, o una herramienta externa
- **Pros:** evita un archivo nuevo.
- **Cons:** los pasos en shell no se pueden probar por separado; una herramienta externa agrega otra dependencia para fijar y revisar.

## Decision
Se eligió la primera opción. También se decidió:

- **Comparar la imagen con su base.** Todo archivo agregado, cambiado o borrado fuera de `/app` se informa. Así no
  hace falta una lista de archivos prohibidos, que dejaría pasar los no previstos.
- **Usar el usuario 10001 sin crearlo.** Crearlo habría modificado archivos del sistema sin aportar nada.
- **Publicar en un workflow aparte y a mano.** El permiso para escribir paquetes no queda al alcance de los Pull Requests. El workflow
  no crea el paquete: GitHub se contradice sobre su visibilidad inicial, y un paquete público no vuelve a privado.

## Consequences
- Archivos nuevos: `Dockerfile`, `.dockerignore`, `compose.yaml`, `scripts/probar_contenedor.py` y `.github/workflows/publicar.yml`.
- Una dependencia nueva de Python en la imagen hace fallar el control hasta sumarla a `THIRD_PARTY_NOTICES.md`.
- Dependabot propone las versiones de las imágenes base. Las de Python quedaron limitadas a 3.12, que es la que admite el proyecto.
- Una propuesta que cambie Node o `uv` en la imagen pide el mismo cambio a mano en `ci.yml`.
- La imagen se construye solo para `linux/amd64`.
