# SAST FEAT-002

| Field | Value |
|-------|-------|
| Ticket | FEAT-002 |
| Tools | bandit 1.9.4, pip-audit, npm audit, npm audit signatures, búsqueda de patrones, lectura del código y pedidos a la aplicación local |
| Date | 2026-12-28 |

Alcance: `app/`, `tests/`, `frontend/`, `pyproject.toml`, `uv.lock`, `README.md` y `.gitignore`, con
el código del commit `20c4118`. Bandit y pip-audit se ejecutaron con `uvx`, sin agregarlos al
proyecto.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | sin claves, contraseñas ni tokens en el código, los tests ni la configuración |
| F-SAST-02 | ✅ | no hay base de datos ni consultas |
| F-SAST-03 | ✅ | no se ejecutan comandos del sistema |
| F-SAST-04 | ✅ | solo se lee JSON propio, con `json.loads`, y se valida al iniciar |
| F-SAST-05 | ✅ | el ID no forma rutas y `StaticFiles` se limita a `frontend/dist`; tres pedidos con `..` codificado respondieron 404 |
| F-SAST-06 | ✅ | React escapa los textos, no se inserta HTML y la CSP es `default-src 'self'` |
| F-SAST-07 | ✅ | el servidor no hace pedidos de red; la pantalla solo llama a su propia API |
| F-SAST-08 | ✅ | no se usa criptografía |
| F-SAST-09 | ✅ | Uvicorn inicia sin depuración ni recarga; `/docs` y `/openapi.json` responden 404 |
| F-SAST-10 | ✅ | la aplicación no escribe logs propios; el registro de Uvicorn incluye el ID buscado, y los datos son simulados |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | la API solo tiene lecturas con GET; no hay cookies ni cambios de estado |
| F-SAST-13 | ✅ | sin vulnerabilidades conocidas: pip-audit en 25 paquetes y npm audit sobre `package-lock.json` |
| F-SAST-14 | ✅ | el servidor valida el formato completo del ID y responde 422 si no coincide; la pantalla limita el campo a 20 caracteres |
| F-SAST-15 | ✅ | los errores 404 y 422 tienen mensajes fijos; la pantalla muestra un texto genérico ante cualquier otra falla |
| F-SAST-16 | ✅ | sin vulnerabilidades conocidas en las mismas dos auditorías |
| F-SAST-17 | ✅ | sin eval, exec ni código dinámico; bandit no informó nada en `app/` |

## Riesgos previstos en el Threat Model

| Riesgo | Comprobación |
|---|---|
| R-01 | Uvicorn escucha solo en 127.0.0.1:8000 |
| R-02 | los datos se validan al iniciar y un test fija IDs, estados y traces |
| R-03 | los pedidos fuera de `frontend/dist` responden 404 |
| R-04 | escape de React y encabezado CSP presentes en la respuesta |
| R-05 | versiones fijas y `npm ci --ignore-scripts`; el registro de npm verificó las firmas de los 101 paquetes instalados |

## Observaciones de severidad baja o informativa

Quedan documentadas las tres que se encontraron. Ninguna bloquea.

- Bandit informó 68 avisos bajos, todos B101 (uso de `assert`) y todos en `tests/`. Es la forma
  normal de escribir tests con pytest.
- `.gitignore` no incluye `.env`. No hay archivos `.env` ni secretos en el proyecto, así que no hay
  nada expuesto. Conviene agregarlo cuando se usen.
- El servidor responde a cualquier encabezado `Host`. Con acceso solo local, datos simulados y una
  API de lectura, el impacto es bajo. Conviene restringirlo si alguna vez maneja datos reales.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
