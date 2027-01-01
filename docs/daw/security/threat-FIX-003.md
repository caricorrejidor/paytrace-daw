# Threat model FIX-003: resumen del M7 e índice de los hitos del curso

| Field | Value |
|-------|-------|
| Ticket | FIX-003 |
| Spec | docs/daw/specs/spec-FIX-003.md |
| Tier | FIX |
| Date | 2027-01-01 |

## Components

| Component | Source in the spec |
|---|---|
| `docs/aprendizajes-m7.md` | Block 1, pasos 1 a 3 |
| `docs/hitos-del-curso.md` | Block 1, pasos 4 y 5 |
| `tests/test_documentacion.py` | Block 1, paso 6 |

## Trust boundaries

- Repositorios de módulos anteriores, uno de ellos privado → repositorio público: pasan solo nombres, fechas, commits y el módulo.
- Computadora de desarrollo → GitHub: se publican los documentos y el test.
- Pull Request → CI: el test lee del disco los documentos de la rama, con permisos de solo lectura.

## STRIDE analysis

### `docs/aprendizajes-m7.md`
- **Spoofing:** el resumen podría leerse como una reflexión de Carina. Su primera línea indica que lo redactó la IA (R-01).
- **Tampering:** editar el archivo podría alterar una reflexión; el control compara las cinco con `a24cddc` (R-02).
- **Repudiation:** cada tema enlaza un PR, una corrida o un informe que se puede consultar.
- **Information Disclosure:** dice que L13 está pendiente, es decir, que faltan controles de seguridad del repositorio. No describe cómo aprovecharlo y los datos son simulados (R-04).
- **Denial of Service:** la aplicación no lee este archivo.
- **Elevation of Privilege:** no es ejecutable ni otorga permisos.

### `docs/hitos-del-curso.md`
- **Spoofing:** una fila podría presentar como entregado un commit sin prueba. Cada una indica su certeza, y M3 y M4 quedan pendientes (R-03).
- **Tampering:** los commits se citan completos; cambiar uno en su repositorio cambiaría su SHA y el enlace dejaría de responder.
- **Repudiation:** el índice distingue lo que dice cada repositorio de lo que falta confirmar.
- **Information Disclosure:** nombra un repositorio privado, `daw-mini`, sin su contenido. GitHub sigue pidiendo permiso para abrirlo (R-05).
- **Denial of Service:** la aplicación no lee este archivo.
- **Elevation of Privilege:** no es ejecutable ni otorga permisos.

### `tests/test_documentacion.py`
- **Spoofing:** no identifica a nadie ni usa credenciales.
- **Tampering:** quien abra un Pull Request puede cambiar el test y el documento a la vez; se ve en el diff (R-06).
- **Repudiation:** cada corrida queda en GitHub Actions con su commit.
- **Information Disclosure:** los mensajes de error muestran solo nombres de temas, módulos y enlaces ya públicos.
- **Denial of Service:** las expresiones regulares recorren textos cortos, sin patrones anidados.
- **Elevation of Privilege:** solo lee archivos y comprueba si existen. No ejecuta comandos ni abre conexiones.

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Nombres de repositorios, fechas, commits y enlaces | public | Versionados en Git | HTTPS hacia GitHub |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Confundir el resumen de la IA con una reflexión de Carina | S | M | M | El resumen indica quién lo redactó |
| R-02 | Alterar una reflexión al editar el archivo | T | L | M | Comparación exacta contra `a24cddc` antes del commit |
| R-03 | Afirmar una entrega sin evidencia | S | M | M | Columna de certeza; M3 y M4 como "Pendiente de confirmación" |
| R-04 | Dar a conocer que faltan controles de seguridad | I | L | L | Se nombra la lección pendiente, sin detallar debilidades; L13 es el ticket siguiente |
| R-05 | Publicar datos del repositorio privado | I | L | L | Solo nombre, fecha y commit; búsqueda de correos, rutas y credenciales en el diff |
| R-06 | Cambiar el test para ocultar un documento incompleto | T | L | L | El diff muestra el test; el ticket agrega casos que prueban que detecta errores |

## Supply chain

No se agregan dependencias ni se ejecuta código de terceros.

## Availability

La aplicación no lee ninguno de estos archivos, así que no hay vectores de denegación de servicio.
