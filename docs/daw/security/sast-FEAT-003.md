# SAST FEAT-003

| Field | Value |
|-------|-------|
| Ticket | FEAT-003 |
| Tools | gitleaks 8.30.1, bandit, pip-audit 2.10.1, npm audit, zizmor 1.34.0 y lectura del código |
| Date | 2026-12-30 |

Alcance: `.github/workflows/ci.yml`, `scripts/pruebas.py`, `tests/`, la configuración de Ruff, Oxlint y
Vitest, `.daw/config.yml` y las dependencias nuevas. Las herramientas se ejecutaron sin agregarlas al
proyecto. La aplicación (`app/`) no cambia.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | gitleaks: sin secretos en los commits de la rama ni en los archivos nuevos; el workflow no usa `secrets`; `.env` está en `.gitignore` |
| F-SAST-02 | ✅ | no hay base de datos ni consultas |
| F-SAST-03 | ✅ | los procesos se inician con listas de argumentos, sin shell; el workflow no interpola datos del Pull Request en ningún comando |
| F-SAST-04 | ✅ | solo se lee JSON que genera Vitest en una carpeta temporal |
| F-SAST-05 | ✅ | los identificadores de test vienen de quien ejecuta el comando en su equipo; el workflow no pasa ninguno |
| F-SAST-06 | ✅ | no se genera HTML |
| F-SAST-07 | ✅ | no hay llamadas de red en el código nuevo |
| F-SAST-08 | ✅ | no se usa criptografía |
| F-SAST-09 | ✅ | no cambia la configuración del servidor |
| F-SAST-10 | ✅ | la salida de los tests contiene solo datos simulados |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | no hay endpoints ni formularios nuevos |
| F-SAST-13 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas, con Ruff y Oxlint incluidos |
| F-SAST-14 | ✅ | se rechazan los identificadores que empiezan con `-` o `@`, que Pytest lee como opciones |
| F-SAST-15 | ✅ | los errores nombran la suite y la causa, sin ocultar el fallo |
| F-SAST-16 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas |
| F-SAST-17 | ✅ | sin eval, exec ni código dinámico en `scripts/` |

## Observaciones

- zizmor no reporta hallazgos en el workflow. Se ejecutó sin conexión, así que no hizo las
  comprobaciones que consultan a GitHub.
- Bandit informa avisos de severidad baja: dos en `scripts/pruebas.py` por usar `subprocess` con una
  lista de argumentos, y los de `tests/` por usar `assert` y `subprocess`. Son usos previstos.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
