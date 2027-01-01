# Aprendizajes del M7

Este documento reúne la evidencia de cada práctica y un borrador de mini-review. Los hechos los redactó
la IA a partir de los registros. Las reflexiones personales quedan marcadas y las escribe Carina.

No se consultaron las lecciones en la plataforma: se siguió el resumen de las consignas que entregó Carina.

## Quién hizo y quién aprobó cada cosa

- DAW registra en `daw/tickets/` el usuario de Git del equipo. Por eso los pasos de FEAT-003 figuran a
  nombre de Carina, aunque los ejecutó la IA dentro de una autorización escrita previa. La marca
  `minimal` indica los cambios de fase que avanzaron sin una confirmación humana en cada paso.
- Un gate de DAW, un check en verde, una revisión de otro agente de IA o la aprobación técnica de un merge
  no son una revisión humana del código. Una revisión humana se registra solo cuando Carina la hace.

## L3 — Primer Pull Request

**Adaptación:** la práctica se documenta sobre los Pull Requests reales de PayTrace, en lugar de crear
otro repositorio.

| PR | Contenido | Etiqueta | Integrado |
|---|---|---|---|
| [#1](https://github.com/caricorrejidor/paytrace-daw/pull/1) | Instalación de DAW | ninguna | 2026-12-28 |
| [#2](https://github.com/caricorrejidor/paytrace-daw/pull/2) | FEAT-001, diagnóstico AM04 | `AI-assisted` | sí |
| [#3](https://github.com/caricorrejidor/paytrace-daw/pull/3) | FEAT-002, consulta web | `AI-assisted` | sí |
| [#4](https://github.com/caricorrejidor/paytrace-daw/pull/4) | Cierre del M6 | ninguna | sí |
| [#5](https://github.com/caricorrejidor/paytrace-daw/pull/5) | FIX-001, licencias y atribuciones | `AI-assisted` | sí |

**Borrador de mini-review**
- Cada Pull Request describe el cambio, sus archivos, sus tests y qué parte hizo la IA.
- Los cinco se integraron sin ninguna review registrada en GitHub y sin controles automáticos.
- El tamaño dificulta revisar: el #3 suma 7.299 líneas en 71 archivos.

**Reflexión de Carina:** pendiente.

## L5 — Integración continua

**Predicción de Carina, anterior a la implementación:**

> Espero que el CI detecte tests fallidos, errores de compilación, problemas de lint, errores de tipos
> y una cobertura inferior al mínimo establecido. Lo que más me interesa es que estas verificaciones se
> ejecuten automáticamente en GitHub, sin depender de que Claude informe que las ejecutó localmente.

**Evidencia**, en el [PR #6](https://github.com/caricorrejidor/paytrace-daw/pull/6):

| Corrida | Commit | Resultado |
|---|---|---|
| [Verde](https://github.com/caricorrejidor/paytrace-daw/actions/runs/52738064234) | `1d1a0c3` | Cinco checks aprobados |
| [Roja a propósito](https://github.com/caricorrejidor/paytrace-daw/actions/runs/52738196661) | `0450c27` | Fallan los dos checks de tests; los otros tres pasan |
| [Verde restaurada](https://github.com/caricorrejidor/paytrace-daw/actions/runs/52738408690) | `e295dd9` | Cinco checks aprobados |

En la corrida roja, los registros nombran los dos tests rotos: `test_operacion_no_encontrada_404` y
`test_aviso_caso_no_cubierto`.

Nombres exactos de los checks: `Tests y cobertura del servidor`, `Tests y cobertura de la pantalla`,
`Estilo`, `Tipos` y `Compilación`.

**Predicción y resultado**

| Predicción | Resultado |
|---|---|
| Tests fallidos | Comprobado en GitHub |
| Compilación, lint, tipos y cobertura | Tienen su check. Se comprobó con defectos reales en una copia local, no en GitHub |
| Ejecución automática, sin depender de lo que informe Claude | Comprobado: GitHub inició las tres corridas |

**Borrador de mini-review**
- El workflow se ejecuta en cada Pull Request y en cada actualización de `main`. Cada job usa una máquina
  nueva, instala las versiones exactas de los lockfiles y termina en menos de 20 segundos.
- El workflow tiene permiso de solo lectura, no usa secretos y fija cada acción por su SHA.
- El CI solo controla lo que se le pide. Una revisión encontró que cambiar el script `test` de la pantalla
  dejaría el check en verde sin probar nada. Quedó anotado para otro ticket.
- Un número también puede estar mal medido: DAW informó 50 % de cobertura de funciones donde había 100 %,
  porque leía un formato anterior del reporte.

**Reflexión de Carina:** pendiente.

## L7 — Protección de `main`

**Predicción de Carina, anterior a la configuración:**

> Considero que main debe exigir un Pull Request, todos los checks aprobados, las conversaciones
> resueltas y el bloqueo de pushes directos y force pushes. No debería existir una excepción por ser
> administradora del repositorio. Como trabajo individualmente, compensaría la ausencia de aprobación
> obligatoria de otro desarrollador mediante revisión independiente de IA y revisión humana propia.

**Configuración:** ruleset [Protección de main](https://github.com/caricorrejidor/paytrace-daw/rules/30885055),
activo sobre la rama por defecto.

| Regla | Valor |
|---|---|
| Pull Request obligatorio | Sí, con 0 aprobaciones |
| Checks obligatorios | Los cinco de L5, solo si los informa GitHub Actions |
| Rama actualizada antes de integrar | Sí |
| Conversaciones resueltas | Sí |
| Descartar aprobaciones obsoletas | Sí |
| Force push y eliminación de `main` | Bloqueados |
| Bypass list | Vacía: tampoco puede saltearlo la administradora |

**Evidencia de los bloqueos**

1. Con el CI en rojo, el estado del PR #6 informado por GitHub fue:

   | Momento | `mergeStateStatus` |
   |---|---|
   | Sin protección | `UNSTABLE`: se podía integrar |
   | Con protección | `BLOCKED` |
   | CI restaurado a verde | `CLEAN` |

   No se intentó ejecutar el merge en rojo: la evidencia es el estado que informa GitHub.

2. Push directo a `main` de un commit vacío, sin cambios de archivos. `main` quedó igual, en `abed280`:

   ```text
   remote: error: GH013: Repository rule violations found for refs/heads/main.
   remote: - Changes must be made through a pull request.
   remote: - 5 of 5 required status checks are expected.
    ! [remote rejected] main (push declined due to repository rule violations)
   ```

**Adaptación del merge:** la consigna propone "squash and merge". PayTrace usa un commit de merge, porque
los registros de DAW y los informes citan commits de cada rama y un squash los dejaría fuera de `main`.

**Borrador de mini-review**
- Un CI en rojo solo avisa. Lo que impide integrar es la regla que exige sus checks.
- Exigir aprobaciones en un proyecto individual lo dejaría trabado, porque nadie puede aprobar su propio
  Pull Request.
- Con la bypass list vacía, la regla vale también para quien administra el repositorio. Esa persona aún
  puede editar o desactivar el ruleset: la protección evita errores, no un cambio deliberado.

**Reflexión de Carina:** pendiente.

## L9 — Code review con IA

**Predicciones de Carina, anteriores a la review**, sobre el
[PR #7](https://github.com/caricorrejidor/paytrace-daw/pull/7) en el commit `c14093b`:

> 1. Podría existir una inconsistencia al mostrar el código de motivo cuando el último evento de la
>    transferencia es una reversa posterior al rechazo. Me interesa comprobar que no se pierda
>    información relevante para la investigación.
> 2. Podrían faltar tests para casos límite, especialmente cuando se combinan los filtros de estado y
>    código de motivo y no existen operaciones que coincidan.
> 3. Podría haber un problema en el ordenamiento de fechas si se comparan como cadenas de texto en lugar
>    de representar correctamente el orden cronológico, considerando distintos husos horarios.

La review la hace un agente de IA que no escribió el código y no conoce estas predicciones.

**Hallazgos y veredictos.** La tabla completa, con archivo, línea, propuesta y los motivos textuales de
Carina, está en el
[comentario del PR #7](https://github.com/caricorrejidor/paytrace-daw/pull/7#issuecomment-8226249779).

| # | Severidad | Hallazgo | Veredicto de Carina | Resultado |
|---|---|---|---|---|
| H1 | Media | La fecha es la del primer evento y nada lo aclara | Aceptar | Corregido: "Inicio" en la fila y en el orden |
| H2 | Baja | No se ve la zona horaria | Postergar | En `docs/mejoras-futuras.md` |
| H3 | Baja | AC01 parece pertenecer a la reversa | Aceptar | Corregido: "Códigos en el recorrido" |
| H4 | Baja | No se filtran las operaciones sin código | Postergar | En `docs/mejoras-futuras.md` |
| H5 | Baja | De 1100 a 1319 px, abrir una operación oculta la lista | Aceptar su revisión | Era una regresión de FEAT-002: corregida |

**Resultado de las predicciones**

| Predicción | Resultado |
|---|---|
| 1. Código de motivo con una reversa posterior | Confirmada en parte: el código no se pierde, pero no se veía que era de un evento anterior (H3) |
| 2. Tests de filtros combinados sin resultados | No confirmada: el caso ya tenía test, en los dos órdenes de elección |
| 3. Fechas comparadas como texto | No confirmada: se comparan como instantes. Lo que confunde es no ver la zona (H2) |

**Borrador de mini-review**
- La review encontró problemas que los tests no podían ver: el código cumplía los requisitos, pero la
  pantalla se podía interpretar mal.
- La review también omitió algo. Al comparar con la spec de FEAT-002 por H5 apareció una segunda
  regresión: textos de 12 y 13 px, cuando el mínimo aprobado es 14.
- H1 y H3 venían de los requisitos. Por eso se corrigieron desde DEFINE y ahora tienen su criterio, AC-12.
- Las dos reglas de FEAT-002 no tenían un test que las protegiera. Ahora lo tienen.

**Reflexión de Carina:** pendiente.

## L11 — Revisión humana

**Revisión de Carina**, sobre el [PR #7](https://github.com/caricorrejidor/paytrace-daw/pull/7) en el commit
`1d80421`, informada el 2027-01-01.

| Aspecto | Registro |
|---|---|
| Tipo | Revisión humana asistida por IA. **No** es una revisión humana independiente |
| Veredicto técnico | Favorable para FEAT-004, dentro de su alcance actual |
| Decisiones confirmadas | H1 a H5 y A1 a A8, incluido rechazar la lista completa si una operación tiene un formato inválido |
| Mejoras prioritarias | A2, como FIX independiente, y A9, aislamiento de evidencias entre tickets y bloques |
| Merge | Este veredicto no lo autoriza: requiere una confirmación aparte |

La revisión llega hasta `1d80421`. El commit que agrega este registro es posterior, lo redactó la IA y solo
cambia documentación.

**Limitaciones de la verificación**
- No consta la revisión de otra persona. Las demás revisiones son de agentes de IA o asistidas por IA.
- La pantalla la comprobaron agentes de IA en un navegador, sin pruebas E2E automáticas (A7). La última vez, la
  del error por una lista inválida, no incluyó el ancho de 320 px ni los clics y el foco.
- El formato se comprueba solo en `/api/operaciones`, no en `/api/operacion` ni en `/api/diagnostico`.
- No hay tests de contrato entre la API y la pantalla (A6).
- DAW no pudo medir la cobertura de `main`, así que no hay comparación con ella. La de esta rama sí se midió.
- En el bloque 1, el hook no exigió por su cuenta el test en rojo, por el defecto de A9. El orden se comprobó
  con los horarios del recibo rojo y del archivo.
- Los recibos de DAW prueban que cada informe está completo, no que sus conclusiones sean correctas.
- Todos los datos son simulados.

**Reflexión de Carina:** pendiente.
