# Decisiones de FEAT-005

Decisiones técnicas que no estaban en la spec. "Claude, por delegación" significa que la usuaria
autorizó las decisiones técnicas, no que haya revisado esta.

| Decisión | Quién | Fecha | Bloque |
|---|---|---|---|
| Gitleaks exceptúa solo las tres huellas conocidas, limitadas a sus rutas | Carina | 2027-01-02 | 1 |
| Antes de la búsqueda se recorre el historial con `git log`: si Git falla, Gitleaks solo lo anota y termina en verde | Claude, por delegación | 2027-01-02 | 1 |
| La autoprueba suma un noveno caso, un archivo marcado como binario, para comprobar `--text` | Claude, por delegación | 2027-01-02 | 1 |
| La excepción acepta recibos de tickets `FEAT` y `FIX` con tres dígitos; otro formato daría aviso | Claude, por delegación | 2027-01-02 | 1 |
| La corrida semanal es los lunes a las 06:17 UTC | Claude, por delegación | 2027-01-02 | 1 |
| La descarga de Gitleaks reintenta hasta tres veces | Claude, por delegación | 2027-01-02 | 1 |
| `tests/test_seguridad.py` repite la normalización de `tests/test_ci.py`, que la spec no permite modificar | Claude, por delegación | 2027-01-02 | 1 |
| Los grupos de Dependabot se llaman `menores-y-correcciones` | Claude, por delegación | 2027-01-02 | 2 |
| Una versión mayor de CodeQL llegaría en dos Pull Requests y sus checks fallarían: se une a mano en uno. Agruparla pediría cambiar la spec, así que queda como límite documentado | Claude, por delegación | 2027-01-02 | 2 |

## Incidentes del proceso

- **Revisión rechazada en el bloque 1.** En la primera ronda, la revisión de calidad encontró que la búsqueda
  terminaba en verde si Git no podía leer el historial. Se reprodujo, se corrigió con un test que falló primero y
  la segunda ronda la aprobó.
- **Ensayos frenados por DAW.** En PLAN y en el bloque 1, un hook bloqueó ensayos que nombraban una carpeta de recibos. Esos
  comandos no se ejecutaron y los controles no se modificaron. La autoprueba del workflow crea una carpeta con ese
  nombre en un repositorio temporal, como pide la spec.
