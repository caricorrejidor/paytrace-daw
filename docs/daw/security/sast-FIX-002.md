# SAST FIX-002

| Field | Value |
|-------|-------|
| Ticket | FIX-002 |
| Tools | gitleaks 8.30.1, pip-audit, npm audit, búsqueda de correos y credenciales, y lectura del diff |
| Date | 2027-01-01 |

Alcance: `docs/aprendizajes-m7.md`, `docs/mejoras-futuras.md` y los registros de FIX-002. El ticket no cambia
código, configuración ni dependencias.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | sin credenciales; el único aviso de gitleaks es un falso positivo, explicado abajo; `.env` está en `.gitignore` |
| F-SAST-02 | ✅ | no hay consultas |
| F-SAST-03 | ✅ | no se agregan comandos |
| F-SAST-04 | ✅ | no se deserializan datos |
| F-SAST-05 | ✅ | no se abren archivos |
| F-SAST-06 | ✅ | es Markdown sin HTML |
| F-SAST-07 | ✅ | los enlaces nuevos apuntan a este repositorio en GitHub y la aplicación no los consulta |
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

- F-SAST-10 se refiere a los archivos de `docs/`. DAW escribe en `daw/tickets/FIX-002/` la ruta local del proyecto
  y el correo `noreply` de GitHub. En `main` ya figuran la ruta, en los cinco tickets anteriores, y el correo, en
  tres. No son credenciales ni una exposición nueva.
- gitleaks marcó un valor con la regla `generic-api-key` en `daw/tickets/FIX-002/receipts/test-coverage.json`, línea
  36. Es el SHA-256 de `frontend/src/api.ts`, un archivo público, y coincide con `sha256sum`. FEAT-004 documentó el
  mismo falso positivo. Lo revisó la IA, no una persona.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
