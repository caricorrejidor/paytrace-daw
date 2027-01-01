# Spec FEAT-004: Bandeja de investigación de transferencias

**OpenSpec change:** openspec/changes/feat-004-bandeja-investigacion

| Field | Value |
|-------|-------|
| Ticket | FEAT-004 |
| Tier | FEATURE |
| Date | 2026-12-31 |
| Spec loops | 5 |
| Loops since last human decision | 1 |

## Summary
Un módulo puro resume cada operación (fecha, último evento y códigos) y `GET /api/operaciones` devuelve
ese resumen. La pantalla filtra y ordena la lista recibida con funciones puras, como explica
`docs/adr/adr-003-filtrar-y-ordenar-en-la-pantalla.md`. El diagnóstico no se modifica. Son cuatro bloques:
la API, la pantalla, las correcciones de la review de IA y la validación de la lista recibida.

El contador de vueltas volvió a 0 al aplicar una decisión de Carina: aceptó A1 entre las
observaciones A1 a A8 del Pull Request #7. Otra vuelta
aplicó sus veredictos sobre H1, H3 y H5. La última solo corrige cómo se escriben los nombres de los tests de
Block 4, para que DAW los lea.

## Coverage: change → blocks
| Requirement | Covered by |
|---|---|
| FR-01 | Block 1, Block 2, Block 3 |
| FR-02 | Block 2 |
| FR-03 | Block 2 |
| FR-04 | Block 2, Block 3 |
| FR-05 | Block 2 |
| FR-06 | Block 2 |
| FR-07 | Block 4 |
| NFR-01 | Block 1. Strategy: un recorrido en memoria por pedido; p95 medido en un test con 100 pedidos |
| NFR-02 | Block 1, Block 2. Strategy: no cambia `app/datos/operaciones.json`; se conserva el rótulo |

## Dependencies between blocks
Block 2 usa los campos que agrega Block 1. Block 3 corrige la pantalla de Block 2: donde difieren, vale
Block 3. Block 4 comprueba los campos que declaran Block 1 y Block 2. Orden: 1, 2, 3, 4.

## Block 1 — Resumen de cada operación en la API

**Files**
- `app/bandeja.py` (new) — `ResumenOperacion` y `resumir`
- `app/main.py` (modified) — `listar_operaciones` devuelve los resúmenes
- `tests/test_bandeja.py` (new) — tests del resumen
- `tests/test_api.py` (modified) — respuesta completa de la lista y su tiempo

**Logic**
Implements FR-01, NFR-01 and NFR-02.
- `resumir(operacion: Operacion) -> ResumenOperacion`, función pura, sin FastAPI ni reloj.
- El trace ya llega ordenado desde la carga: `momento` sale del primer evento y `ultimo_evento` es el
  tipo del último.
- `codigos_motivo` reúne los códigos distintos en el orden del trace. No usa las reglas del
  diagnóstico: un código es un dato del trace, no una causa.
- La lista conserva el orden por ID que da la carga.

**API contract**
- Method + path: `GET /api/operaciones`
- Request: sin parámetros
- Response: lista de id (string), estado (string), momento (string ISO 8601 o null), ultimo_evento (string o null) y codigos_motivo (lista de string)
- Error codes: ninguno propio; 200 con la lista
- Auth: ninguna; escucha solo en 127.0.0.1 y los datos son simulados

**Data model**
- `ResumenOperacion`, dataclass inmutable en memoria: id (not null, unique), estado (not null),
  momento (nullable), ultimo_evento (nullable) y codigos_motivo (tupla, not null, default vacía). No
  se guarda y no lleva índices.

**Input validation**
- No recibe datos del analista. El trace se valida en la carga, que no cambia: tipo, código y formato.

**Error handling**
- Trace vacío (evento faltante) — `momento` y `ultimo_evento` en null y `codigos_motivo` vacío, sin lanzar un error.

**Required tests**
- [ ] test_lista_operaciones_con_estado — validates AC-01 y AC-11: respuesta completa de las cinco operaciones, comparada con valores escritos en el test
- [ ] test_resumen_con_codigos_distintos — validates AC-02: AC01 y AB05 en el orden del trace
- [ ] test_resumen_no_repite_codigos — validates AC-02: dos AB05 dan uno solo
- [ ] test_resumen_sin_codigos — validates AC-02: lista vacía
- [ ] test_resumen_con_evento_faltante — sad path, trace vacío
- [ ] test_responde_en_dos_segundos_p95 — validates AC-10: suma la ruta de la lista, con 100 pedidos

**Completion criterion**
Pasan los tests de Python y `GET /api/operaciones` devuelve los datos esperados del change.

## Block 2 — Bandeja en la pantalla

**Files**
- `frontend/src/api.ts` (modified) — campos nuevos de `ResumenOperacion`; `Operacion` declara id, estado y trace
- `frontend/src/bandeja.ts` (new) — tipos, `opcionesDe` y `prepararBandeja`
- `frontend/src/componentes/ListaOperaciones.tsx` (modified) — filtros, orden, conteo y columnas nuevas
- `frontend/src/estilos.css` (modified) — ancho de la bandeja, filtros y filas
- `frontend/src/bandeja.test.ts` (new) — tests del filtro y del orden
- `frontend/src/App.test.tsx` (modified) — tests de la bandeja en la pantalla
- `README.md` (modified) — descripción de la bandeja
- `AGENTS.md` (modified) — comando de compilación

El comando de compilación entra en `AGENTS.md` por la comparación que DAW hace al clasificar: el CI lo
ejecuta y ese archivo no lo declara (`.daw-work/context-check-FEAT-004.md`).

**Logic**
Implements FR-01, FR-02, FR-03, FR-04, FR-05, FR-06 and NFR-02.

Filtro y orden, en `bandeja.ts`:
- `prepararBandeja(operaciones, filtros, orden)` devuelve una lista nueva, sin modificar la recibida.
  Los filtros de estado y código se combinan con "y"; un filtro vacío no restringe.
- El orden es "recientes" (inicial), "antiguas" o "id". Las fechas se comparan como instantes, con
  `Date.parse`; ante la misma fecha decide el ID. Una operación sin fecha va al final.
- `opcionesDe(operaciones)` da los estados y los códigos presentes, sin repetir y en orden alfabético.

Controles, en `ListaOperaciones.tsx`:
- Tres `<select>` con etiqueta: "Estado", "Código de motivo" y "Ordenar por". La primera opción de los
  dos filtros es "Todos". Las del orden: "Más recientes primero", "Más antiguas primero" e "ID".
- Los filtros y el orden son estado de `ListaOperaciones`, que sigue montada al abrir una operación;
  así se conservan al volver. `App.tsx` y `Buscador.tsx` no cambian: la búsqueda consulta la API y no
  depende de la lista.
- `titulo` pasa a `RefObject<HTMLHeadingElement | null>`, para llevarle el foco al quitar los filtros.
- El aviso con `role="status"` sigue siendo el mismo nodo antes y después de cargar. Con la lista
  cargada dice "Mostrando 1 de 5 operaciones" y es visible: deja de usar `solo-lector`.

Tabla:
- Columnas con encabezado visible: "Operación" (ID y fecha), "Último evento", "Código de motivo" y
  "Estado". El código va en su propia columna porque puede no pertenecer al último evento. Sin códigos
  muestra "Sin código".
- El botón contiene solo el ID. La fecha va fuera, en un `<time dateTime>`.
- La fecha se recorta del texto ISO, como en `Trace.tsx`, para no convertirla a la zona del navegador:
  "05/01/2026 09:15". Sin fecha muestra "Sin eventos", y el último evento también.
- Límite conocido: la hora no indica su zona. Si la lista mezclara zonas, el orden por instante podría
  parecer incorrecto. Los datos actuales usan una sola.
- Sin resultados, la tabla no se muestra.
- Los textos se muestran como texto de React, sin HTML (R-01 del modelo de amenazas).

Estilos:
- `select` comparte alto, borde y tipografía con `button` e `input`.
- La lista mide 460 px, con un ancho por columna. El corte de una sola vista sube de 1100 a 1320 px:
  en ese ancho el detalle mide 860 px, contra 852 en el corte actual.
- El área del botón, su foco y el borde de la fila actual cubren las cuatro columnas, ubicados respecto
  de la fila.
- En celular se conservan las cuatro columnas con texto más chico: a 320 px no hay desplazamiento
  horizontal ni texto cortado.

Tests existentes que se adaptan sin quitar comprobaciones:
- La API simulada (`responder`) suma los tres campos nuevos, como la API real.
- `test_carga_de_la_lista_se_anuncia` espera el conteo, en el mismo nodo.
- `test_trace_muestra_eventos_y_datos` busca el código dentro del recorrido.
- `test_estado_pendiente_no_parece_falla` busca los estados en la tabla y en el detalle, no en el filtro.

**Data model**
- Reutiliza `ResumenOperacion` de Block 1 — sin cambios de esquema; restricciones declaradas ahí: id not
  null y unique, estado not null, momento y ultimo_evento nullable, codigos_motivo not null, default vacía.

**Input validation**
- Los tres controles son `<select>`: solo admiten las opciones ofrecidas, sin texto libre ni un largo máximo que validar.

**Error handling**
- Filtros sin resultados (combinación rechazada por todas las filas) — "Ninguna operación coincide con los filtros" en el aviso visible y un botón "Quitar filtros", que los vacía, conserva el orden y lleva el foco al título de la lista.
- Error al cargar la lista — se conserva el mensaje actual, sin filtros ni tabla.

**Required tests**

En `frontend/src/bandeja.test.ts`:
- [ ] test_ordena_como_instantes — validates AC-06, con zonas horarias distintas, en los dos órdenes por fecha
- [ ] test_ordena_por_id — con fechas cuyo orden difiere del orden por ID
- [ ] test_empate_se_ordena_por_id — validates AC-07, en los dos órdenes por fecha
- [ ] test_operacion_sin_fecha_va_al_final — fecha faltante, en los dos órdenes por fecha
- [ ] test_opciones_salen_de_los_datos — sin valores repetidos ni ausentes

En `frontend/src/App.test.tsx`:
- [ ] test_muestra_lista_con_estados — validates AC-01 y AC-07: encabezados y todas las celdas, de la más reciente a la más antigua, sin causa
- [ ] test_varios_codigos_o_ninguno — validates AC-02: "AC01, AB05", "Sin código" y "Sin eventos"
- [ ] test_filtra_por_estado — validates AC-03: filas y aviso visible "Mostrando 1 de 5 operaciones", sin la clase que lo oculta
- [ ] test_filtra_por_codigo — validates AC-04, incluida una operación con dos códigos
- [ ] test_filtros_sin_resultados_y_quitarlos — validates AC-05, sad path: mensaje visible, botón, foco y vuelta a las cinco
- [ ] test_cambia_el_orden — validates AC-06: elige cada opción por su texto y comprueba las filas
- [ ] test_buscar_una_operacion_filtrada — validates AC-08
- [ ] test_volver_conserva_filtros_y_orden — validates AC-09
- [ ] test_rotulo_datos_simulados — validates AC-11, con el texto completo del rótulo
- [ ] test_error_al_cargar_la_lista — sad path, error de conexión: sin filtros ni tabla

**Completion criterion**
Pasan las dos suites con cobertura de 80 % o más, y `lint`, `typecheck` y `build` terminan sin errores.
En un navegador, a 1440, 1024 y 320 px, no hay desplazamiento horizontal ni texto cortado, y toda la
fila responde al mouse y muestra el foco del teclado.

## Block 3 — Correcciones de la review de IA

**Files**
- `frontend/src/componentes/ListaOperaciones.tsx` (modified) — rótulos del inicio y de los códigos
- `frontend/src/estilos.css` (modified) — anchos, tamaño de texto y filas apiladas
- `frontend/src/App.test.tsx` (modified) — test nuevo y textos que cambian
- `frontend/src/estilos.test.ts` (new) — tests de las dos reglas de FEAT-002
- `frontend/vite.config.ts` (modified) — Vitest entrega el contenido de la hoja de estilos a su test
- `README.md` (modified) — la fecha y el orden se describen como inicio

**Logic**
Implements FR-01 and FR-04. No cambian la API, el filtro ni el criterio de orden.

Rótulos (H1 y H3):
- La fecha va precedida por "Inicio", fuera del `<time>`: "Inicio 05/01/2026 16:05". Sin fecha sigue
  diciendo "Sin eventos", sin "Inicio".
- Las opciones del orden son "Inicio más reciente primero", "Inicio más antiguo primero" e "ID". Sus valores internos no cambian.
- La columna se titula "Códigos en el recorrido", como la sección "Recorrido por emisor" del detalle. El
  filtro conserva "Código de motivo", el término de `PRD.md`.
- Las celdas de último evento y de códigos llevan su rótulo en `data-rotulo`, que la hoja de estilos
  muestra cuando no se ven los encabezados. Con el rótulo delante, el dato queda en minúscula, como lo
  da la API: "Último evento: reversa del débito".

Anchos y texto (H5). Block 2 se apartó de `docs/daw/specs/spec-FEAT-002.md` en dos reglas, que se restituyen:
- **Vista única solo por debajo de 1100 px.** La lista mide 340 px entre 1100 y 1359 px, y 500 px desde
  1360. El detalle mide 760 px en el caso más angosto, contra 852 en FEAT-002.
- **Texto de 14 px o más** en toda la pantalla.
- Si la lista tiene menos de 430 px de contenido, medidos con `@container`, no entran cuatro columnas de 14 px:
  cada fila se apila. Arriba, el ID y el estado; debajo, el inicio, el último evento y los
  códigos, cada uno con su rótulo. Los encabezados se ocultan a la vista.
- El área del botón, su foco y el borde de la fila actual siguen cubriendo toda la fila.

Diferencias con FEAT-002 que se mantienen, porque la lista ahora tiene cuatro datos por fila:
- La lista mide 340 o 500 px, y no 248.
- En la lista, el código va en color neutro. El color de falla queda para el recorrido, donde el código
  se ve junto al evento que lo trajo.

Tests existentes que se adaptan sin quitar comprobaciones: los que citan "Código de motivo" como
encabezado, la fecha sin "Inicio" y las opciones del orden. "Inicio" y la fecha van en un solo elemento, para que
`filas()` siga leyendo todos los textos de la tabla.

**Data model**
- Reutiliza `ResumenOperacion` de Block 1 — sin cambios de esquema; restricciones declaradas ahí: id not
  null y unique, estado not null, momento y ultimo_evento nullable, codigos_motivo not null, default vacía.

**Input validation**
- Los controles siguen siendo `<select>`: solo admiten las opciones ofrecidas, sin texto libre ni un largo máximo que validar.

**Error handling**
- Operación sin eventos (fecha faltante) — "Sin eventos" en lugar de la fecha, sin el rótulo "Inicio".

**Required tests**

En `frontend/src/App.test.tsx`:
- [ ] test_rotulos_del_inicio_y_de_los_codigos — validates AC-12, con OP-0005: "Inicio" en la fila, los encabezados y el rótulo de las dos celdas; una operación con fecha faltante no dice "Inicio"
- [ ] test_ordena_por_inicio — validates AC-06 y AC-07: textos de las tres opciones, la inicial y las filas de cada orden por fecha

En `frontend/src/estilos.test.ts`:
- [ ] test_vista_unica_solo_debajo_de_1100_px — la regla que oculta la lista está dentro del corte de 1100 px
- [ ] test_texto_de_14_px_o_mas — ningún tamaño de la hoja de estilos baja de 14 px

Los tests de `frontend/src/estilos.test.ts` leen la hoja de estilos con `?raw` y fallan si llega vacía, como la
entrega Vitest por defecto. Evitan que las reglas se pierdan, pero no
comprueban cómo se ve la pantalla. Eso se hace en un navegador.

**Completion criterion**
Pasan las dos suites con cobertura de 80 % o más, y `lint`, `typecheck` y `build` terminan sin errores. En
un navegador, de 1920 a 320 px: lista y operación juntas desde 1100 px, ningún texto visible menor a
14 px, sin desplazamiento horizontal ni texto cortado, y toda la fila responde al mouse y muestra el foco.

## Block 4 — Validación de la lista recibida

**Files**
- `frontend/src/api.ts` (modified) — `listarOperaciones` comprueba la respuesta antes de devolverla
- `frontend/src/App.test.tsx` (modified) — tests de la respuesta inválida y de los valores desconocidos
- `docs/mejoras-futuras.md` (modified) — registro de A2 a A8. Lo escribe el orquestador, no el implementador

**Logic**
Implements FR-07. Hoy `pedir<T>` devuelve el JSON como `T` sin mirarlo. Si falta `codigos_motivo`,
`opcionesDe` falla durante el render y React desmonta la pantalla.

- `listarOperaciones` recibe la respuesta como `unknown` y la comprueba con una guarda de tipo escrita a
  mano, sin dependencias nuevas. Si no cumple, lanza un `Error`; `App.tsx` ya lo convierte en la fase
  "error" y `ListaOperaciones.tsx` ya muestra el mensaje. Ninguno de los dos cambia.
- La comprobación es de todo o nada: un solo elemento inválido rechaza la lista completa.
- Se comprueba el formato, no el valor: `estado`, `ultimo_evento` y los códigos aceptan cualquier texto.
  Un campo adicional se ignora, para que la API pueda crecer.
- `pedir<T>` no cambia para la consulta por ID ni para el diagnóstico.

**Data model**
- Reutiliza `ResumenOperacion` de Block 1 — sin cambios de esquema; restricciones declaradas ahí: id not
  null y unique, estado not null, momento y ultimo_evento nullable, codigos_motivo not null, default vacía.

**Input validation**
- Respuesta: una lista; puede estar vacía. Cada elemento es un objeto, no null ni texto.
- Los cinco campos tienen que estar: el contrato de Block 1 nunca los omite. En FR-07, una fecha o un
  evento "ausente" es el valor null de ese contrato; un campo que falta es un formato inválido.
- `id` y `estado`: texto.
- `momento`: null, o texto `AAAA-MM-DDTHH:MM:SS`, con fracción de segundo opcional de cualquier largo y zona
  `Z` o `±HH:MM`, que `Date.parse` interprete. Son las variantes que emite la API. No alcanza con
  `Date.parse`, que también acepta textos como "1".
- `ultimo_evento`: null o texto. Puede tener texto aunque `momento` sea null.
- `codigos_motivo`: lista de textos; puede estar vacía.
- Sin largo máximo: la respuesta viene del mismo origen, no del analista.
- Límites conocidos: no se comprueban IDs repetidos, que la carga ya rechaza, ni días inexistentes como el
  30 de febrero, que `Date.parse` acepta y la API no puede emitir.

**Error handling**
- Respuesta 200 con formato inválido, o cuyo cuerpo no es JSON — el mensaje de error existente de la lista, sin filtros ni tabla; la búsqueda por ID sigue disponible.

**Required tests**

En `frontend/src/App.test.tsx`:
- [ ] `test_lista_con_formato_invalido_muestra_error` — validates AC-13, sad path: recorre un caso inválido por cada regla de "Input validation", además de una lista con una sola operación inválida entre válidas y un cuerpo que no es JSON; en cada caso comprueba el mensaje completo y que no haya tabla ni filtros, y al final abre una operación desde el buscador
- [ ] `test_valores_desconocidos_no_son_un_error` — validates AC-14: un estado, un evento y un código desconocidos, con un campo adicional, se muestran en la fila y en los filtros; se aceptan fechas con `Z`, con `+00:00` y con seis decimales; la misma operación sin `codigos_motivo` sí da el error, lo que prueba que se juzga el formato y no el valor

**Completion criterion**
Los dos tests fallan antes del cambio y pasan después. Pasan las dos suites con cobertura de 80 % o más, y
`lint`, `typecheck` y `build` terminan sin errores. `package.json` y `package-lock.json` no cambian.

## Final verification
Las dos suites pasan con el comando único, los cinco checks del CI quedan en verde y el diagnóstico no
tiene cambios en `git diff`.
