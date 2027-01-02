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

**Reflexión de Carina:**

> Lo que más valoro del PR es que permite centralizar la trazabilidad de los cambios, las decisiones y las
> revisiones antes de integrarlos.
>
> La pestaña que más utilizaría es Files changed, porque me permite analizar el código generado por la IA.
>
> Mientras que git push publica los commits en una rama remota, un PR propone su integración y permite
> revisarlos antes del merge.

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
  dejaría el check en verde sin probar nada. Quedó anotado para otro ticket, en `docs/mejoras-futuras.md`.
- Un número también puede estar mal medido: DAW informó 50 % de cobertura de funciones donde había 100 %,
  porque leía un formato anterior del reporte.

**Reflexión de Carina:**

> Le pedí a la IA que implementara un CI en GitHub Actions para validar automáticamente tests, cobertura,
> estilo, tipos y compilación. Detectamos que un check podía quedar en verde sin ejecutar realmente los tests si
> se modificaba el script de testing, por lo que registramos esa mejora pendiente. Comprobamos el funcionamiento
> del CI provocando fallos intencionales en dos tests y restaurándolos posteriormente. Aprendí que no alcanza con
> confiar en lo que informa la IA: necesito evidencias verificables e independientes.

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

**Reflexión de Carina:**

> Protegí main exigiendo Pull Requests, checks aprobados, conversaciones resueltas y bloqueando los pushes
> directos y force pushes, sin excepciones para administradores. Incorporé además la obligación de mantener la
> rama actualizada antes del merge, para evitar integrar cambios sobre una base desactualizada.
>
> Como trabajo individualmente, dejé las aprobaciones obligatorias en cero, compensando parcialmente la ausencia
> de revisión humana independiente mediante revisión de agentes de IA y mi propia revisión.
>
> Comprobé que GitHub bloqueaba la integración cuando el CI estaba en rojo y rechazaba los pushes directos.
> Aprendí la diferencia entre establecer una regla y garantizar su cumplimiento mediante enforcement.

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

**Reflexión de Carina:**

> La revisión independiente de IA detectó problemas de interpretación de los datos y de diseño responsive que no
> había anticipado. De mis tres predicciones, una se confirmó parcialmente y las otras dos no, porque la
> implementación ya contemplaba esos escenarios.
>
> De los cinco hallazgos iniciales, ninguno fue descartado como falso positivo, aunque dos quedaron postergados
> por su impacto y alcance.
>
> En futuras revisiones agregaría al prompt la comparación con las especificaciones anteriores, la búsqueda de
> regresiones, los casos límite y la justificación de la severidad de cada hallazgo.
>
> Aprendí que el valor de la revisión con IA no está en aceptar automáticamente sus observaciones, sino en
> evaluarlas con criterio técnico y funcional.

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

**Reflexión de Carina:**

> Realicé una revisión humana asistida por IA de mi propio PR, priorizando la lógica de negocio, la calidad de
> los datos y la confiabilidad de las evidencias.
>
> Una decisión funcional importante que evalué y confirmé fue rechazar la lista completa de transferencias cuando
> una operación presenta un formato inválido, evitando que una lista parcial pueda interpretarse como completa.
>
> También decidí detener el merge hasta renovar las evidencias de verificación y priorizar el aislamiento de
> evidencias entre tickets. Postergué mejoras de menor impacto para no ampliar innecesariamente el alcance.
>
> Aprendí que tener todos los tests en verde no garantiza que el producto sea correcto ni que sus evidencias sean
> confiables. La IA puede asistir en el análisis, pero la responsabilidad de evaluar los riesgos y autorizar la
> integración sigue siendo humana. Reconozco que mi revisión tampoco reemplaza una revisión humana independiente.

## L13 — Seguridad del repositorio

**Predicción de Carina, anterior a la implementación**, del 2026-12-30:

> Los riesgos que detecto son la publicación accidental de secretos, vulnerabilidades en dependencias y
> problemas de seguridad en código generado por IA. Ya comprobamos en M6 que Gitleaks no encontró secretos,
> pero eso no garantiza que el código sea seguro ni protege automáticamente las futuras modificaciones. Espero
> incorporar controles preventivos y análisis automatizados en cada PR.

**Configuración de GitHub**, consultada con la API el 2027-01-02, antes (03:13 UTC) y después (04:04 UTC) del cambio:

| Control | Antes | Después |
|---|---|---|
| Secret Scanning | Desactivado | Activo |
| Push Protection | Desactivada | Activa |
| Alertas de Dependabot | Desactivadas | Activas |
| Correcciones de seguridad de Dependabot | Desactivadas | Activas |
| Acciones fijadas por SHA | No exigidas | Exigidas |

La regla de `main` sumó los tres checks de seguridad a los cinco de L5 y bloquea las alertas altas o críticas de
CodeQL. El cambio está en un [comentario del PR #10](https://github.com/caricorrejidor/paytrace-daw/pull/10#issuecomment-8298955045).

Los controles versionados están en [`seguridad.yml`](../.github/workflows/seguridad.yml),
[`dependabot.yml`](../.github/dependabot.yml) y [`.gitleaks.toml`](../.gitleaks.toml). El motivo de cada decisión
está en el [ADR-004](adr/adr-004-controles-de-seguridad-versionados.md).

**Evidencia de los controles**

1. Push Protection, el 2027-01-02T04:05:55Z. Se intentó subir un token clásico de GitHub ficticio, aleatorio y sin
   cuenta asociada, desde un clon temporal a la rama `prueba/push-protection`. GitHub lo rechazó. Fragmento de
   la respuesta:

   ```text
   remote: error: GH013: Repository rule violations found for refs/heads/prueba/push-protection.
   remote:     - Push cannot contain secrets
   remote:       —— GitHub Personal Access Token ——————————————————————
   ```

   La rama no se creó. No se usó la opción de saltear el bloqueo y el clon se borró.
2. Gitleaks, en el equipo y con los mismos pasos del workflow, el 2027-01-02 a las 04:20 UTC. Revisó 210 commits:
   todas las ramas del equipo, hasta `8a9523f`. Con la excepción de tres huellas conocidas hubo 0 hallazgos. Sin
   ella, 14 avisos, y todos son esas huellas.
3. Autoprueba de Gitleaks, en el equipo: los nueve casos dieron lo esperado. Dos ponen un token ficticio dentro
   de un recibo de DAW, y los detectó.
4. CodeQL 2.27.7, en el equipo: 0 alertas en el código de PayTrace y 12 altas en scripts de `.daw/`. Las 12 avisan de
   posibles datos sensibles escritos en la salida o en archivos. Un agente de seguridad independiente las clasificó
   como falsas: el dato que llega a la salida es el nombre de la variable que guarda la credencial, no su valor.
   GitHub mostró las mismas 12 al analizar `main`. Carina autorizó descartar solo esas, y la justificación de cada
   una está en el [cierre del PR #10](https://github.com/caricorrejidor/paytrace-daw/pull/10#issuecomment-8299104117). DAW no se modificó.
5. Dependencias, con `pip-audit` y `npm audit`: 0 vulnerabilidades conocidas.

En el [PR #10](https://github.com/caricorrejidor/paytrace-daw/pull/10), los ocho checks terminaron en verde: Gitleaks revisó 217 commits sin hallazgos y CodeQL
dio 0 alertas en las líneas que cambiaban. Después del merge, Dependabot revisó las dependencias y ninguna
necesitaba actualizarse. Todavía no se lo vio proponer un cambio, y tampoco se provocó una falla para ver el bloqueo
por alertas.

**Predicción y resultado**

| Predicción | Resultado |
|---|---|
| Publicación accidental de secretos | Comprobado en GitHub: rechazó un push con un token ficticio |
| Vulnerabilidades en dependencias | Las alertas están activas. Hoy no hay vulnerabilidades conocidas, así que no se observó ninguna alerta |
| Problemas de seguridad en código generado por IA | Comprobado en el equipo y en GitHub: 0 alertas en PayTrace y 12 en DAW, clasificadas como falsas y descartadas con autorización de Carina |
| Que Gitleaks no encuentre secretos no alcanza | Confirmado: la búsqueda podía quedar en verde sin leer el historial |
| Controles preventivos y análisis en cada Pull Request | Comprobado en GitHub: Push Protection está activa y los tres checks de seguridad corrieron en el PR #10 |

**Limitaciones de los controles**
- **CodeQL:** no analiza shell, así que los hooks de `.claude/` quedan sin cubrir.
- **Gitleaks:** no revisa los mensajes de commit. Si el check Secretos falla, el registro no dice en qué archivo: hay
  que repetir la búsqueda en el equipo.
- **Avisos de más:** una versión nueva de `frontend/src/api.ts` hace fallar el check hasta sumar su huella. Un
  conflicto de merge en un recibo con una huella conocida también puede hacerlo fallar. Seguiría fallando hasta
  ajustar la excepción, porque el merge queda en el historial.
- **Versiones a mano:** Dependabot no actualiza las de uv, Node ni Gitleaks en los workflows.
- **CodeQL en dos partes:** una versión mayor llegaría en dos Pull Requests. Ninguno pasaría los checks por separado:
  hay que unirlos a mano.
- **Ocultamiento en DAW:** reconoce solo dos credenciales de su configuración. Un secreto escrito en un título o en una
  revisión dependería de Push Protection y de Gitleaks.
- **Push Protection:** alguien con permiso de escritura puede saltearla si indica un motivo.
- **Corrida semanal:** GitHub la apaga tras 60 días sin actividad en el repositorio.

**Borrador de mini-review técnico**, redactado por la IA
- Cada control mira un momento distinto: Push Protection, antes de que el secreto llegue a GitHub; Gitleaks y
  CodeQL, en el Pull Request; Dependabot, cuando aparece una versión o una vulnerabilidad nueva.
- Un control en verde puede no haber controlado nada. Una revisión encontró que la búsqueda de Gitleaks terminaba
  bien aunque Git fallara al leer el historial. Se corrigió antes de integrar.
- Por eso el check Secretos se prueba a sí mismo: antes de buscar, comprueba que detecta secretos ficticios.
- La excepción de Gitleaks abarca tres huellas exactas en dos tipos de recibo, no los archivos completos.
- Un aviso no es una vulnerabilidad confirmada, y tampoco se descarta sin analizarlo.

**Reflexión de Carina:**

> Aprendí que incorporar controles de seguridad no garantiza por sí solo que el repositorio esté protegido.
> También es necesario verificar que estos controles realmente funcionen y cubran aquello que deben analizar.
>
> Un ejemplo fue descubrir que Gitleaks podía dar un resultado exitoso sin revisar todo el historial del
> repositorio.
>
> También entendí que la seguridad necesita diferentes capas: prevención antes del push, análisis estático,
> detección de secretos y control de dependencias.
>
> La IA puede detectar y analizar vulnerabilidades, pero la decisión de aceptar riesgos, descartar alertas o
> autorizar una integración debe seguir siendo humana.

## Resumen integrador del M7

Este resumen lo redactó la IA a partir de los registros del proyecto. No es una reflexión de Carina: las
suyas están en cada lección. Abarca L3, L5, L7, L9, L11 y L13.

**El M7 está completo** desde que se integró FEAT-005, el ticket de L13, en el [PR #10](https://github.com/caricorrejidor/paytrace-daw/pull/10). El código de cada
módulo está en [hitos del curso](hitos-del-curso.md).

### 1. Pull Requests y trazabilidad

- Un Pull Request reúne el cambio, su motivo, sus pruebas y las decisiones. El
  [#7](https://github.com/caricorrejidor/paytrace-daw/pull/7) conserva los hallazgos y el veredicto de cada uno.
- Integrar con un commit de merge mantiene en `main` los commits que citan los informes.
- El tamaño dificulta revisar: los PR #6 y #7 superan las 3.000 líneas, más de la mitad en registros y
  documentos.

### 2. Integración continua y gates automáticos

- El CI corre en GitHub, así que su resultado no depende de lo que informe la IA.
- Un check solo vale si puede fallar. Por eso se provocó una
  [corrida roja](https://github.com/caricorrejidor/paytrace-daw/actions/runs/52738196661) a propósito.
- Los gates de DAW y el CI se complementan: DAW controla el proceso y el CI ejecuta los controles.

### 3. Protección de ramas

- El CI avisa; la regla de `main` impide integrar. El
  [ruleset](https://github.com/caricorrejidor/paytrace-daw/rules/30885055) exige Pull Request y checks, sin excepciones.
  Al cerrar el M7 eran ocho: cinco del CI y tres de seguridad.
- También bloquea las alertas altas o críticas de CodeQL, como explica la
  [sección L13](#l13--seguridad-del-repositorio).
- La protección evita errores, no un cambio deliberado: quien administra el repositorio puede editar la regla.

### 4. Code review asistido por IA

- La review encontró cinco problemas que los tests en verde no mostraban. Están en el
  [comentario del PR #7](https://github.com/caricorrejidor/paytrace-daw/pull/7#issuecomment-8226249779).
- También se le escapó una regresión, que apareció al comparar con la spec anterior.
- Cada hallazgo necesita un veredicto humano: tres se corrigieron y dos se postergaron.

### 5. Revisión humana y decisiones por riesgo

- Carina priorizó la lógica de negocio, la calidad de los datos y la confiabilidad de las evidencias. Su revisión
  está en la [sección L11](#l11--revisión-humana).
- El impacto, el riesgo y el alcance definieron qué se corregía antes de integrar y qué pasaba a
  [mejoras futuras](mejoras-futuras.md).
- Fue una revisión asistida por IA y sobre un cambio propio. No consta la de otra persona.

### 6. Seguridad del código generado

- Los siete tickets anteriores a FEAT-005, de FEAT-001 a FEAT-004 y de FIX-001 a FIX-003, tienen su modelo de amenazas y su
  análisis de seguridad en [`docs/daw/security/`](daw/security/). Ninguno terminó con vulnerabilidades abiertas.
- Esos análisis combinan herramientas y lectura de la IA. DAW comprueba que el informe esté completo, no que
  acierte.
- Un aviso también se verifica: los de Gitleaks en FEAT-004 eran huellas de archivos, no credenciales, como
  explica su [informe](daw/security/sast-FEAT-004.md).
- En esos siete tickets los controles se corrieron en el equipo. FEAT-005 los lleva a GitHub, como anticipó la
  [propuesta de FEAT-003](../openspec/changes/feat-003-ci-github-actions/proposal.md).
- GitHub rechazó un push con un token ficticio, como muestra la [sección L13](#l13--seguridad-del-repositorio). En
  el PR #10, Gitleaks y CodeQL corrieron en GitHub y terminaron en verde.
- CodeQL encontró 12 alertas altas en scripts de DAW. Un análisis independiente las clasificó como falsas, y Carina
  autorizó descartarlas, como consta en el [cierre del PR #10](https://github.com/caricorrejidor/paytrace-daw/pull/10#issuecomment-8299104117).

### 7. Harness Engineering y confiabilidad de las evidencias

El *harness* es lo que rodea al agente: instrucciones, hooks, gates, tests, CI y reglas de `main`.

- Una instrucción se puede pasar por alto; un control que bloquea, no tan fácil. Lo importante conviene
  apoyarlo en un control.
- Una evidencia vale para un contenido exacto. En FEAT-004 vencieron los recibos y Carina detuvo el merge
  hasta renovarlos, como cuentan la sección L11 y el [informe de verificación](daw/reports/verify-FEAT-004.md).
- El control también se prueba: los controles documentales de FIX-002 se ensayaron con errores a propósito, según
  su [informe de tests](daw/reports/tests-FIX-002.md).

### 8. Limitaciones descubiertas en DAW

Son de la versión 0.57.1. El detalle y las pruebas están en el
[comentario del PR #8](https://github.com/caricorrejidor/paytrace-daw/pull/8#issuecomment-8288679525).

| Limitación | Cómo se manejó en el M7 |
|---|---|
| Un FIX sin bloques no permite medir la cobertura (F-VER-08) | Spec con un solo bloque |
| QUICK-FIX cuenta los registros del propio DAW | Se usó FIX para los cambios documentales |
| Puede aceptar revisiones de otro ticket (A9) | Se hicieron las revisiones propias del ticket. Se recomienda apartar las evidencias viejas antes de empezar otro |
| No mide la cobertura de `main` para compararla | Queda como aviso en la verificación |
| El cierre de un ticket no llega a `main` | Desde FEAT-003 se publica en un comentario de su Pull Request |

Los controles de DAW no se modificaron.

## Registros de cierre en DAW

DAW deja de commitear sus registros después del gate `pr`, y el cierre ocurre después del merge. Por eso, en
`main`, los `state.json` de FEAT-003 y FEAT-004 siguen en `CLOSEOUT`. No se corrigen a mano: esta tabla deja
constancia del cierre y remite a su evidencia.

| Ticket | `CLOSEOUT → IDLE` | Merge | CI de `main` en ese commit | Evidencia del cierre |
|---|---|---|---|---|
| FEAT-003 | 2026-12-30T11:34:38Z | `606306583c1fafa39be2ab99b13c200ddf552267` | [Aprobado](https://github.com/caricorrejidor/paytrace-daw/actions/runs/52741482405) | [Comentario del PR #6](https://github.com/caricorrejidor/paytrace-daw/pull/6#issuecomment-8274565173) |
| FEAT-004 | 2027-01-01T04:49:51Z | `6865df0221f29d500d80c80c89004202af598688` | [Aprobado](https://github.com/caricorrejidor/paytrace-daw/actions/runs/53089766265) | [Comentario del PR #7](https://github.com/caricorrejidor/paytrace-daw/pull/7#issuecomment-8274565501) |

- Cada comentario conserva los eventos originales de DAW y su SHA-256.
- La IA ejecutó las transiciones y redactó los comentarios. Carina autorizó su publicación. Nada de esto es una
  revisión humana del código.
- FEAT-003 conserva el evento de cierre, pero no la carpeta del ticket en IDLE: DAW la restauró al abrir
  FEAT-004.
