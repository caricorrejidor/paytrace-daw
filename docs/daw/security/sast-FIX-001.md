# SAST FIX-001

| Field | Value |
|-------|-------|
| Ticket | FIX-001 |
| Tools | gitleaks 8.30.1, bandit 1.9.4, pip-audit 2.10.1, npm audit y lectura del código |
| Date | 2026-12-30 |

Alcance: `.gitignore`, `THIRD_PARTY_NOTICES.md`, `licenses/daw/` y `tests/test_licencias.py`. Las
herramientas se ejecutaron sin agregarlas al proyecto. La aplicación no cambia.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | gitleaks: sin secretos en el historial de la rama ni en los archivos nuevos; `.env` ya está en `.gitignore` |
| F-SAST-02 | ✅ | no hay base de datos ni consultas |
| F-SAST-03 | ✅ | el test invoca `git` con una lista de argumentos fijos, sin shell ni entrada externa |
| F-SAST-04 | ✅ | no se deserializan datos |
| F-SAST-05 | ✅ | las rutas del test salen de constantes y de un documento del repositorio |
| F-SAST-06 | ✅ | no se genera HTML |
| F-SAST-07 | ✅ | no hay llamadas de red |
| F-SAST-08 | ✅ | SHA-256 solo para comprobar que los textos no cambiaron |
| F-SAST-09 | ✅ | no cambia la configuración del servidor |
| F-SAST-10 | ✅ | no se escriben logs |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | no hay endpoints ni formularios nuevos |
| F-SAST-13 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas; no hay dependencias nuevas |
| F-SAST-14 | ✅ | no hay entrada externa |
| F-SAST-15 | ✅ | no cambia el manejo de errores de la aplicación |
| F-SAST-16 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas |
| F-SAST-17 | ✅ | sin eval, exec ni código dinámico |

## Observaciones

- Bandit informa 14 avisos de severidad baja en `tests/test_licencias.py`: 9 por usar `assert` y 5
  por invocar `git` con `subprocess`. Son usos normales en un test y no hay entrada externa.
- Los registros de DAW guardan la ruta local del proyecto en `daw/tickets/FIX-001/config.json`, igual
  que en los tickets anteriores. No es un secreto, pero es un dato personal que quedaría visible si el
  repositorio se publica.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
