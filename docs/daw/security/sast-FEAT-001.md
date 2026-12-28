# SAST FEAT-001

| Field | Value |
|-------|-------|
| Ticket | FEAT-001 |
| Tools | bandit 1.9.4, pip-audit 2.10.1, búsqueda de patrones y lectura del código |
| Date | 2026-12-28 |

Alcance: `app/dominio.py`, `app/diagnostico.py`, `tests/`, `pyproject.toml`, `uv.lock` y
`.gitignore`, con el código del commit `f18e38d`. Las herramientas se ejecutaron con `uvx`, sin
agregarlas al proyecto.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | sin claves, contraseñas ni tokens en el código, los tests ni la configuración |
| F-SAST-02 | ✅ | no hay base de datos ni consultas |
| F-SAST-03 | ✅ | no se ejecutan comandos del sistema |
| F-SAST-04 | ✅ | no se deserializan datos |
| F-SAST-05 | ✅ | no se accede a archivos |
| F-SAST-06 | ✅ | no se genera HTML |
| F-SAST-07 | ✅ | no hay llamadas de red |
| F-SAST-08 | ✅ | no se usa criptografía |
| F-SAST-09 | ✅ | no hay servidor ni modo de depuración |
| F-SAST-10 | ✅ | no se escriben logs |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | no hay endpoints ni formularios |
| F-SAST-13 | ✅ | pip-audit: sin vulnerabilidades conocidas en los 8 paquetes de `uv.lock` |
| F-SAST-14 | ✅ | no hay entrada externa; la función recibe un objeto del dominio y los códigos de motivo son una lista cerrada |
| F-SAST-15 | ✅ | el único error propio tiene un mensaje fijo, sin datos de la operación |
| F-SAST-16 | ✅ | pip-audit: sin vulnerabilidades conocidas en los 8 paquetes de `uv.lock` |
| F-SAST-17 | ✅ | sin eval, exec ni código dinámico; bandit no encontró problemas |

## Observaciones

- `.gitignore` no incluye `.env`. Hoy no hay archivos `.env` ni variables de entorno en el
  proyecto, así que no hay nada expuesto. Conviene agregarlo cuando el proyecto use secretos.
- La búsqueda de nombres de archivo sensibles solo encontró los ejemplos propios de DAW en
  `.daw/rules/examples/check-facts/credential/`, que esta rama no modifica.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
