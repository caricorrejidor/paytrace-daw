# SAST FEAT-004

| Field | Value |
|-------|-------|
| Ticket | FEAT-004 |
| Tools | gitleaks 8.30.1, bandit, pip-audit, npm audit y lectura del código |
| Date | 2026-12-31 |

Alcance: `app/bandeja.py`, `app/main.py` y los cambios en `frontend/src/`. El ticket no agrega ni
cambia dependencias. Un agente que no escribió el código clasificó los primeros cuatro avisos y revisó el cambio. Las
correcciones de la review (`641d3f5`) las revisó Claude: cambian textos y estilos, sin datos ni entradas nuevas.
La validación de la lista recibida (`888e95f`) la revisó otro agente que no escribió el código, y clasificó los
11 avisos.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | sin secretos; los 11 avisos de gitleaks son falsos positivos, explicados abajo; `.env` está en `.gitignore` |
| F-SAST-02 | ✅ | no hay base de datos ni consultas |
| F-SAST-03 | ✅ | la aplicación no inicia procesos |
| F-SAST-04 | ✅ | solo se lee el JSON propio con los datos simulados, sin cambios en el ticket |
| F-SAST-05 | ✅ | las rutas de archivos son fijas |
| F-SAST-06 | ✅ | React escapa los textos; no se inserta HTML, y la política de contenido sigue vigente |
| F-SAST-07 | ✅ | el servidor no hace pedidos salientes |
| F-SAST-08 | ✅ | no se usa criptografía |
| F-SAST-09 | ✅ | no cambia la configuración del servidor; sin modo debug |
| F-SAST-10 | ✅ | no se registran datos |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | los endpoints son de solo lectura |
| F-SAST-13 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas |
| F-SAST-14 | ✅ | la lista no recibe parámetros; el servidor valida los datos al cargarlos y la pantalla comprueba la lista recibida (`frontend/src/api.ts`) |
| F-SAST-15 | ✅ | la pantalla muestra un mensaje genérico, sin detalles internos |
| F-SAST-16 | ✅ | sin dependencias nuevas |
| F-SAST-17 | ✅ | sin código dinámico |

## Falsos positivos

gitleaks marcó 11 valores con la regla `generic-api-key`, todos en recibos de DAW. Son la huella
SHA-256 de `frontend/src/api.ts`: recalculada en cada commit, coincide.

| Archivo | Commit |
|---|---|
| `daw/tickets/FEAT-004/receipts/test-coverage.json:36` | 909b432 y 549da70 |
| `daw/tickets/FEAT-004/receipts/test-green-1.json:37` | 909b432 |
| `daw/tickets/FEAT-004/receipts/test-green-2.json:47` | 549da70 |
| `daw/tickets/FEAT-004/receipts/test-green-1.json:38` | 6a9185c |
| `daw/tickets/FEAT-004/receipts/test-green-3.json:36` | 09432f8 |
| `daw/tickets/FEAT-004/receipts/test-coverage.json:36` | 68053e8 |
| `daw/tickets/FEAT-004/receipts/test-green-1.json:39` | 68053e8 |
| `daw/tickets/FEAT-004/receipts/test-green-2.json:48` | 68053e8 |
| `daw/tickets/FEAT-004/receipts/test-green-3.json:37` | 68053e8 |
| `daw/tickets/FEAT-004/receipts/test-green-4.json:35` | 68053e8 |

## Observaciones

- Bandit informa dos avisos de severidad baja en `scripts/pruebas.py`, que el ticket no cambia. Ya se
  revisaron en FEAT-003.
- La expresión que comprueba las fechas no se degrada con textos largos: un millón de decimales tarda 7 ms.
- Las respuestas de `/api/operacion` y `/api/diagnostico` no se comprueban en la pantalla. Es un riesgo de
  robustez, no de seguridad, y está en `docs/mejoras-futuras.md`.
- Un estado llamado `constructor` mostraría un ícono vacío, sin otro efecto. Es anterior a este cambio y la API
  no puede emitirlo, porque sus estados son una lista cerrada.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
