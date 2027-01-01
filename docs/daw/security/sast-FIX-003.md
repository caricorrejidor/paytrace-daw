# SAST FIX-003

| Field | Value |
|-------|-------|
| Ticket | FIX-003 |
| Tools | gitleaks 8.30.1, bandit, pip-audit, npm audit, búsqueda de correos y credenciales, y lectura del diff |
| Date | 2027-01-01 |

Alcance: `tests/test_documentacion.py`, `docs/hitos-del-curso.md`, `docs/aprendizajes-m7.md` y los registros de
FIX-003. El ticket no cambia la aplicación, la configuración ni las dependencias.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | sin credenciales; el único aviso de gitleaks es un falso positivo, explicado abajo; `.env` está en `.gitignore` |
| F-SAST-02 | ✅ | no hay consultas |
| F-SAST-03 | ✅ | no se agregan comandos |
| F-SAST-04 | ✅ | el test solo lee texto: no usa `eval` ni deserializa datos |
| F-SAST-05 | ✅ | el test abre dos documentos fijos y los `.md` que ellos enlazan, y rechaza las rutas que salen del repositorio. No recibe datos de la aplicación |
| F-SAST-06 | ✅ | es Markdown sin HTML |
| F-SAST-07 | ✅ | los enlaces nuevos apuntan a GitHub; ni el test ni la aplicación los consultan |
| F-SAST-08 | ✅ | no se usa criptografía |
| F-SAST-09 | ✅ | no cambia la configuración del servidor |
| F-SAST-10 | ✅ | no se escriben logs; los documentos no incluyen correos ni rutas locales |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | no hay endpoints ni formularios nuevos |
| F-SAST-13 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas |
| F-SAST-14 | ✅ | no hay entrada externa |
| F-SAST-15 | ✅ | no cambia el manejo de errores |
| F-SAST-16 | ✅ | sin dependencias nuevas |
| F-SAST-17 | ✅ | sin código dinámico |

## Observaciones

- Bandit informa 19 avisos de severidad baja, B101, por usar `assert` en `tests/test_documentacion.py`. Es la forma
  normal de escribir tests con pytest y ese archivo no forma parte de la aplicación.
- gitleaks marcó un valor con la regla `generic-api-key` en `daw/tickets/FIX-003/receipts/test-coverage.json`, línea
  36. Es el SHA-256 de `frontend/src/api.ts`, un archivo público, y coincide con `sha256sum`. Es el mismo falso
  positivo de FEAT-004 y FIX-002. Lo revisó la IA, no una persona.
- El índice nombra el repositorio privado `daw-mini`, con un commit y su fecha, sin enlace ni contenido.
- DAW escribe en `daw/tickets/FIX-003/` la ruta local del proyecto y el correo `noreply` de GitHub, igual que en
  los tickets anteriores. No son credenciales.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
