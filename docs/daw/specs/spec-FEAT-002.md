# Spec FEAT-002: Consultar y diagnosticar transferencias simuladas desde la web

**OpenSpec change:** openspec/changes/feat-002-consulta-web

| Field | Value |
|-------|-------|
| Ticket | FEAT-002 |
| Tier | FEATURE |
| Date | 2026-12-28 |
| Spec loops | 3 |
| Loops since last human decision | 1 |

## Summary
Un solo proceso FastAPI carga las operaciones desde un JSON a memoria, expone tres rutas de lectura
y sirve la pantalla React ya compilada. El diagnóstico sale de `diagnosticar`, que no se modifica.
Son tres bloques: datos, API y pantalla con su arranque. La elección del frontend está en
`docs/adr/adr-001-frontend-react-servido-por-fastapi.md`.

Corrección desde CODE, 2026-12-28: la usuaria aprobó el diseño visual final, que reemplaza al que fijaba
Block 3. Solo cambia la presentación; Block 1, Block 2 y la API quedan igual.

## Coverage: change → blocks
| Requirement | Covered by |
|---|---|
| FR-01 | Block 1, Block 2, Block 3 |
| FR-02 | Block 2, Block 3 |
| FR-03 | Block 1, Block 2, Block 3 |
| FR-04 | Block 2, Block 3 |
| FR-05 | Block 2, Block 3 |
| FR-06 | Block 2, Block 3 |
| NFR-01 | Block 3. Strategy: el script `start` instala, compila y levanta el servidor |
| NFR-02 | Block 2. Strategy: datos en memoria y motor puro, sin red ni disco por pedido; p95 medido en un test |
| NFR-03 | Block 1, Block 2, Block 3. Strategy: única fuente de datos en el repositorio, CSP que impide conexiones externas y rótulo en la pantalla |

## Dependencies between blocks
Block 2 usa el dominio y la carga de Block 1. Block 3 usa la API de Block 2. Orden: 1, 2, 3.

## Block 1 — Datos simulados

**Files**
- `app/dominio.py` (modified) — `Emisor`, `FORMATO_ID`, evento "aceptación del proveedor", y `momento` y `emisor` en `Evento`
- `app/almacenamiento.py` (new) — lee el JSON y devuelve las operaciones en memoria
- `app/datos/operaciones.json` (new) — las cinco operaciones simuladas
- `tests/test_almacenamiento.py` (new) — tests de la carga

**Logic**
Implements FR-01 and FR-03 (datos), NFR-03.
- `Emisor`: StrEnum con "origen", "proveedor" y "banco destino".
- `Evento` suma al final `momento: datetime | None = None` y `emisor: Emisor | None = None`. El motor
  no los usa y así los tests de FEAT-001 quedan sin cambios. La carga los exige siempre.
- `cargar_operaciones(ruta: Path) -> dict[str, Operacion]`: ordena las operaciones por ID y cada
  trace por `momento`; ante el mismo momento conserva el orden del archivo.
- `FORMATO_ID` es la única definición del formato del ID; la usan la carga y la API.
- La ruta del JSON se calcula desde `__file__`, no desde el directorio actual.
- En el archivo, los eventos de OP-0005 están desordenados a propósito.

**Data model**
- Entity operación: id (string, not null, unique, formato `OP-` y 4 dígitos), estado (not null, valor
  de `EstadoOperacion`), trace (lista not null).
- Entity evento: id (string, not null, unique dentro de la operación), momento (ISO 8601 con zona
  horaria, not null), tipo (not null), emisor (not null), codigo_motivo (nullable, default null).
- Sin índices: es un diccionario en memoria por ID.

**Input validation**
- El archivo es la única entrada: campos obligatorios presentes, valores dentro de cada enum, formato
  del ID (7 caracteres, `OP-` y 4 dígitos), momento con zona horaria.

**Error handling**
- Archivo faltante o JSON mal formado — `DatosInvalidosError` con la ruta; la aplicación no inicia.
- Campo faltante — el mismo error, con el ID de la operación o su posición si no tiene un ID válido; no inicia.
- Valor inválido en estado, tipo, emisor, código, momento o ID — el mismo error; no inicia.
- ID duplicado de operación, o de evento dentro de una operación — el mismo error; no inicia.

**Required tests**
- [ ] test_carga_las_cinco_operaciones — validates AC-01 y AC-12: IDs, estados y secuencia de tipos y códigos de cada trace, iguales a la tabla del change
- [ ] test_trace_ordenado_por_momento — validates AC-05: un archivo desordenado queda del más antiguo al más nuevo
- [ ] test_eventos_con_hora_y_emisor — validates AC-05: ningún evento sin momento ni emisor
- [ ] test_archivo_faltante_o_mal_formado_rechazado — sad path
- [ ] test_campo_faltante_rechazado — sad path, incluido el ID
- [ ] test_valor_invalido_rechazado — sad path, un caso por campo, incluido un momento sin zona horaria
- [ ] test_id_duplicado_rechazado — sad path, operación y evento

**Completion criterion**
Pasan los tests nuevos y los 59 casos de FEAT-001 sin modificar sus archivos.

## Block 2 — API de consulta y diagnóstico

**Files**
- `app/main.py` (new) — rutas, encabezados de seguridad y archivos de la pantalla
- `app/diagnostico.py` (modified) — suma `ResultadoDiagnostico` y `resolver_pedido`; `diagnosticar` no cambia
- `pyproject.toml`, `uv.lock` (modified) — FastAPI y Uvicorn; HTTPX solo para tests
- `tests/test_api.py` (new) — tests de la API
- `tests/test_resolver_pedido.py` (new) — tests de los avisos

**Logic**
Implements FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, NFR-02 and NFR-03.
- `resolver_pedido(operacion) -> ResultadoDiagnostico(diagnostico, aviso)`: exactamente uno de los
  dos tiene valor. Primero evalúa si la operación es OK y da el aviso de FR-05, porque el motor lanza
  el mismo error para OK y para casos no cubiertos. Después llama al motor: `CasoNoCubiertoError` se traduce al
  aviso de FR-06; en otro caso devuelve lo que da `diagnosticar`.
- `crear_app(operaciones, carpeta_web) -> FastAPI`; `app` la usa con los datos reales. Las rutas solo
  validan el ID, buscan y responden.
- La ruta de `frontend/dist` se calcula desde `__file__`. Si `carpeta_web` existe, se sirve en `/`. Sin compilar, la API funciona igual y `/` da 404.
- Las respuestas controladas (200, 404 y 422) llevan `Content-Security-Policy: default-src 'self';
  base-uri 'none'; form-action 'self'; frame-ancestors 'none'` y `X-Content-Type-Options: nosniff`. Sin CORS y sin páginas de documentación automática.

**API contract**
- Method + path: `GET /api/operaciones` · `GET /api/operacion?id=` · `GET /api/diagnostico?id=`
- Request: id (string, query) en las dos últimas; ausente equivale a vacío
- Response de operaciones: lista de id (string) y estado (string)
- Response de operacion: id, estado y trace; cada evento con id, tipo, codigo_motivo (string o null), momento (string ISO 8601) y emisor
- Response de diagnostico: diagnostico (causa, eventos_citados, recomendacion, evidencia_recomendacion; o null) y aviso (string o null)
- Error codes: 404 y 422, con el mensaje del change en `detail`
- Auth: ninguna; escucha solo en 127.0.0.1 y los datos son simulados

El ID viaja como parámetro y no en la ruta: así un texto vacío o con "/" llega a la misma validación.

**Input validation**
- id: string, máximo 7 caracteres, formato exacto `OP-` y 4 dígitos ASCII, distingue mayúsculas.

**Error handling**
- ID inválido o vacío — 422 "Ingresá un ID con formato OP-0000".
- Operación no encontrada — 404 "Operación no encontrada".

**Required tests**
- [ ] test_lista_operaciones_con_estado — validates AC-01
- [ ] test_operacion_existente_sin_diagnostico — validates AC-02
- [ ] test_operacion_no_encontrada_404 — validates AC-03, sad path, en las dos rutas
- [ ] test_id_invalido_422 — validates AC-04, sad path, en las dos rutas: "op1", "op-0001", vacío, ausente, con salto de línea final y con dígitos no ASCII
- [ ] test_trace_en_orden_con_datos — validates AC-05
- [ ] test_diagnostico_igual_al_motor — validates AC-06: OP-0001, OP-0003 y OP-0004, comparado con valores escritos en el test
- [ ] test_operacion_ok_recibe_aviso — validates AC-08
- [ ] test_caso_no_cubierto_recibe_aviso — validates AC-09
- [ ] test_responde_en_dos_segundos_p95 — validates AC-11: 20 pedidos por operación y por tipo, medidos en la API sin navegador
- [ ] test_encabezados_impiden_conexiones_externas — validates AC-12
- [ ] test_sirve_la_pantalla_compilada — con una carpeta temporal, y 404 sin ella

**Completion criterion**
Pasan todos los tests de Python y la cobertura de líneas, ramas y funciones es de 80 % o más.

## Block 3 — Pantalla web y arranque

**Files**
- `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/index.html` (new) — proyecto y scripts `start`, `build` y `test`
- `frontend/src/main.tsx`, `frontend/src/App.tsx` (new) — entrada y estado de la pantalla
- `frontend/src/api.ts` (new) — tipos y llamadas a la API
- `frontend/src/componentes/ListaOperaciones.tsx`, `frontend/src/componentes/Buscador.tsx`, `frontend/src/componentes/Trace.tsx`, `frontend/src/componentes/Diagnostico.tsx` (new) — partes de la pantalla
- `frontend/src/estilos.css` (new) — estilos y adaptación a cada ancho
- `frontend/src/fuentes/` (new) — IBM Plex Sans y Mono en pesos 400, 500 y 600 (seis `.woff2`) y sus dos licencias OFL
- `frontend/src/App.test.tsx` (new) — tests de la pantalla con la API simulada
- `README.md` (new) — requisitos previos, comando, dirección, uso, tests y problemas frecuentes
- `AGENTS.md` (modified) — filas del frontend en Stack, `frontend/` en Folder structure y comando de sus tests en Testing
- `.gitignore` (modified) — `frontend/node_modules/`, `frontend/dist/`, `frontend/coverage/`

**Logic**
Implements FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, NFR-01 and NFR-03.
- La pantalla no contiene reglas de diagnóstico ni de formato del ID: muestra lo que responde la API.
- Al consultar se borra lo anterior, y la respuesta de una consulta vieja se descarta si ya hay otra.
- La hora y la fecha se recortan del texto de los datos, sin convertirlas a la zona del navegador. La fecha
  se escribe como "5 de enero de 2026".
- **Dirección visual:** los valores (colores, tamaños, medidas y movimiento) están en
  `docs/daw/specs/decisions-FEAT-002.md`. Fondo casi negro, texto claro, fallida en coral y OK en
  celeste, siempre con ícono y texto. El amarillo se usa solo en la evidencia citada. Contraste de
  texto 4,5:1 o más y texto de 14 px o más.
- **Tipografía:** IBM Plex, servida desde el propio origen, sin paquetes nuevos. Mono solo para datos.
- **Encabezado de la operación:** ID, estado, fecha, cantidad de eventos y segundos entre el primero y el último.
  Sin eventos, dice solo "Sin eventos".
- **Diagnóstico:** va arriba del trace y se pide con un botón, que desaparece al llegar la respuesta. La
  causa es el título, con su rótulo: "Causa: no concluyente". Siguen la recomendación, los eventos citados
  y la evidencia de la recomendación. Los IDs son enlaces amarillos al evento en el trace. Los campos vacíos dicen "Sin eventos".
- **Avisos:** en color neutro. Si el texto tiene ": ", se ve como título y párrafo, sin perder ninguna
  palabra ni signo para el lector de pantalla. No se muestran los rótulos de los cuatro campos.
- **Trace:** se titula "Recorrido por emisor". Tres carriles del mismo ancho, en orden origen, proveedor
  y banco destino; el que no tiene eventos dice "Sin eventos". Los eventos siguen en orden cronológico, unidos
  por una línea, con los segundos desde el anterior. Solo los eventos citados se señalan, con fondo
  amarillo y el texto oculto "(evento citado)"; un ID que esté solo en la evidencia de la recomendación no
  se señala en el trace.
- **Foco:** pasa al título de la operación al abrirla, al título del resultado al llegar el diagnóstico y al
  título de la lista al volver. Vale para todos los anchos.
- **Anchos:** desde 1100 px, lista a la izquierda y operación a la derecha. Por debajo se ve la lista o la
  operación, con "Volver a operaciones", que descarta también un pedido en curso. Por debajo de 760 px
  el trace es una sola línea y el emisor se lee como texto. Sin desplazamiento horizontal desde 320 px.
- Si una consulta falla, la lista y el buscador siguen visibles en todos los anchos.
- `start`: `npm ci --ignore-scripts --prefer-offline && npm run build && uv run --directory .. --locked
  uvicorn app.main:app --host 127.0.0.1 --port 8000`. Se ejecuta desde la raíz con
  `npm --prefix frontend start`; npm usa `frontend/` como directorio, por eso `--directory ..`.
- `build.assetsInlineLimit: 0`, para que la CSP no bloquee recursos incrustados.
- Dependencias: react y react-dom. De desarrollo: vite, @vitejs/plugin-react, typescript, los tipos de
  React, vitest, @vitest/coverage-v8, jsdom, @testing-library/react y @testing-library/dom.
- Cobertura mínima de 80 % en `vite.config.ts`, sin contar `main.tsx`.

**Input validation**
- ID buscado: string; el campo admite hasta 20 caracteres y se envía codificado. El formato permitido
  lo decide la API.

**Error handling**
- ID inválido o no encontrado — muestra el mensaje de la API y ninguna operación consultada.
- API sin respuesta o con error inesperado — "No se pudo completar la consulta. Intentá de nuevo". En el
  diagnóstico, el trace queda a la vista y el botón sigue activo para reintentar.

**Required tests**
- [ ] test_muestra_lista_con_estados — validates AC-01
- [ ] test_consulta_por_busqueda_y_por_lista — validates AC-02: sin diagnóstico hasta pedirlo
- [ ] test_no_encontrada_muestra_mensaje — validates AC-03, sad path
- [ ] test_id_invalido_o_vacio_muestra_mensaje — validates AC-04, sad path; borra la operación anterior
- [ ] test_trace_muestra_eventos_y_datos — validates AC-05
- [ ] test_diagnostico_muestra_cuatro_campos — validates AC-06, con campos vacíos indicados
- [ ] test_senala_solo_los_eventos_citados — validates AC-07
- [ ] test_aviso_operacion_ok — validates AC-08
- [ ] test_aviso_caso_no_cubierto — validates AC-09: el texto completo, con los dos puntos
- [ ] test_rotulo_datos_simulados — validates AC-12
- [ ] test_error_de_conexion_muestra_mensaje — sad path, la API no responde
- [ ] test_descarta_respuesta_vieja — dos consultas seguidas, queda la última
- [ ] test_error_en_diagnostico_conserva_el_trace — sad path, el error permite reintentar
- [ ] test_recorrido_por_emisor — carriles con su cantidad de eventos y segundos entre eventos
- [ ] test_enlaces_a_la_evidencia — cada ID citado lleva a su evento del trace
- [ ] test_volver_a_operaciones — vuelve a la lista y descarta un pedido en curso
- [ ] test_foco_en_cada_paso — título de la operación, título del resultado y lista
- [ ] test_estado_pendiente_no_parece_falla — sin color ni ícono de fallida
- [ ] test_arranque_en_copia_nueva — validates AC-10: comprobación manual, clon limpio y solo el comando del README; se registra la salida. Incluye recorrer las cinco operaciones en el navegador, sin errores de CSP en la consola

**Completion criterion**
Pasan los tests de la pantalla con cobertura de 80 % o más, `npm run build` termina sin errores de
tipos, la comprobación de arranque responde en `http://127.0.0.1:8000` y la usuaria aprueba el
aspecto viendo la pantalla.

## Final verification
- `uv run pytest` y `npm --prefix frontend test` pasan, con cobertura de 80 % o más en líneas, ramas y funciones. En Python, los tres valores salen de `coverage.json` con el comando de la spec de FEAT-001.
- En el navegador, entre 320 y 1920 px: sin desplazamiento horizontal, sin errores de CSP y nada en amarillo antes de la respuesta ni en operaciones sin eventos citados.
- `npm --prefix frontend start` en un clon limpio deja la aplicación en `http://127.0.0.1:8000`.
- Con la aplicación iniciada, las cinco operaciones muestran lo que indica el change.
- Sin cambios de esquema ni migraciones. Rollback: revertir el merge.
