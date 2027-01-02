# SAST FEAT-005

| Field | Value |
|-------|-------|
| Ticket | FEAT-005 |
| Tools | gitleaks 8.30.1, CodeQL 2.27.7, bandit, pip-audit, npm audit y lectura del código |
| Date | 2027-01-02 |

Alcance: `.github/workflows/seguridad.yml`, `.github/dependabot.yml`, `.gitleaks.toml`, `tests/test_seguridad.py` y
`tests/test_documentacion.py`. El ticket no cambia `app/` ni `frontend/` y no agrega dependencias. Las herramientas
se corrieron en el equipo sobre todo el repositorio. Dos agentes que no escribieron el código revisaron cada bloque.

| Rule | Verdict | Notes |
|---|---|---|
| F-SAST-01 | ✅ | 210 commits sin hallazgos; los 14 avisos que hay sin la excepción son las tres huellas de `frontend/src/api.ts`; los valores de prueba se arman al correr; `.env` está en `.gitignore` |
| F-SAST-02 | ✅ | no hay base de datos ni consultas |
| F-SAST-03 | ✅ | los comandos del workflow no reciben datos del Pull Request |
| F-SAST-04 | ✅ | sin eval ni lectura de datos no confiables |
| F-SAST-05 | ✅ | las rutas de archivos son fijas |
| F-SAST-06 | ✅ | la pantalla no cambia |
| F-SAST-07 | ✅ | la única descarga es Gitleaks, desde una dirección fija y con su SHA-256 comprobado |
| F-SAST-08 | ✅ | SHA-256 para comprobar la descarga y armar valores de prueba |
| F-SAST-09 | ✅ | no cambia la configuración del servidor |
| F-SAST-10 | ✅ | Gitleaks corre con `--redact`: el registro no muestra el valor encontrado |
| F-SAST-11 | ✅ | no hay carga de archivos |
| F-SAST-12 | ✅ | no hay endpoints nuevos |
| F-SAST-13 | ✅ | pip-audit y npm audit: sin vulnerabilidades conocidas |
| F-SAST-14 | ✅ | el ticket no agrega entradas |
| F-SAST-15 | ✅ | el ticket no agrega mensajes de la aplicación |
| F-SAST-16 | ✅ | sin dependencias nuevas; las acciones están fijadas por SHA |
| F-SAST-17 | ✅ | sin código dinámico |

## CodeQL sobre todo el repositorio

- **PayTrace:** 0 alertas en Python y en JavaScript/TypeScript.
- **DAW:** 12 alertas altas en `.daw/scripts/`, anteriores a este ticket. Un agente de seguridad independiente las clasificó
  como falsas. El dato que llega a la salida es el nombre de la variable que guarda la credencial, no su valor.
- **Decisión:** la clasificación y el descarte en GitHub los decide Carina. Al escribir este informe no se descartó ninguna. El cuadro
  y la decisión quedan en el Pull Request.

| Regla | Lugares |
|---|---|
| Dato sensible en la salida | `daw.py:427`, `transition.py:706` |
| Dato sensible en un archivo | `daw_receipt.py:397` y `:532`, `daw_lease.py:622`, `daw_worker.py:216`, `session-boot.py:591`, `transition.py:677` y `:840`, `validate-transition.py:3308`, `:3398` y `:3434` |

## Observaciones

- **Ocultamiento en DAW, riesgo medio, anterior a este ticket.** DAW reconoce solo dos credenciales de su configuración. Un
  secreto escrito en un título, un motivo o una revisión quedaría en sus registros. Push Protection puede frenarlo si
  reconoce el formato, y Gitleaks lo busca después del push. No se corrige acá: el proceso no permite modificar `.daw/` y Carina
  pidió informar sin ampliar el alcance. No se encontraron credenciales publicadas.
- Bandit informa dos avisos de severidad baja en `scripts/pruebas.py`, que el ticket no cambia. Ya se revisaron en
  FEAT-003.
- Una revisión del bloque 1 encontró que la búsqueda de secretos quedaba en verde si Git no podía leer el historial. Se
  corrigió antes de este informe.

## Suppressions
None.

Total: 17 clean, 0 vulnerabilities (0 critical, 0 high)
Result: PASSED
