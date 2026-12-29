## ADDED Requirements

Términos: los de `PRD.md`. "Operaciones simuladas" son las cinco de `proposal.md`, OP-0001 a OP-0005.

### Requirement: FR-01 Lista de operaciones
THE sistema SHALL mostrar todas las operaciones simuladas, cada una con su ID y su estado, para que el analista sepa cuáles puede consultar.

#### Scenario: AC-01 Lista con estados
- **WHEN** el analista abre la aplicación
- **THEN** THE sistema SHALL mostrar exactamente las cinco operaciones simuladas, con OP-0002 en estado OK y las otras cuatro en estado fallida

### Requirement: FR-02 Consulta por ID
THE sistema SHALL mostrar la operación cuyo ID indica el analista, porque el ID es el dato con el que empieza una investigación.

#### Scenario: AC-02 Operación existente
- **WHEN** el analista busca "OP-0001" o la elige en la lista
- **THEN** THE sistema SHALL mostrar el ID, el estado y el trace de OP-0001, sin diagnóstico hasta que el analista lo pida

#### Scenario: AC-03 Operación inexistente
- **IF** el analista busca "OP-9999"
- **THEN** THE sistema SHALL mostrar "Operación no encontrada" y ninguna operación consultada

#### Scenario: AC-04 ID vacío o mal escrito
- **IF** el analista busca "op1", "op-0001" o un texto vacío
- **THEN** THE sistema SHALL mostrar "Ingresá un ID con formato OP-0000", sin mostrar ninguna operación consultada ni "Operación no encontrada"

### Requirement: FR-03 Trace cronológico
THE sistema SHALL mostrar los eventos de la operación consultada del más antiguo al más nuevo, para que el analista siga lo que pasó en orden.

#### Scenario: AC-05 Eventos en orden y con sus datos
- **WHEN** el analista consulta OP-0005
- **THEN** THE sistema SHALL mostrar sus 4 eventos del más antiguo al más nuevo, cada uno con su ID, hora, tipo y emisor, y con el código AC01 en el rechazo

### Requirement: FR-04 Diagnóstico con evidencia
THE sistema SHALL mostrar, cuando el analista lo pide, el diagnóstico que FEAT-001 da para la operación consultada, para que la causa se vea junto con su prueba.

#### Scenario: AC-06 Los cuatro campos del diagnóstico
- **WHEN** el analista pide el diagnóstico de OP-0001, OP-0003 u OP-0004
- **THEN** THE sistema SHALL mostrar la causa, los eventos citados, la recomendación y la evidencia de la recomendación exactamente como los da FEAT-001, e indicar de forma explícita los campos vacíos

#### Scenario: AC-07 Eventos citados señalados en el trace
- **WHEN** el analista ve el diagnóstico de OP-0001, OP-0003 u OP-0004
- **THEN** THE sistema SHALL señalar en el trace todos los eventos citados y ningún otro

### Requirement: FR-05 Operación sin fallo
THE sistema SHALL avisar que no hay un fallo para investigar cuando el analista pide el diagnóstico de una operación OK, porque PayTrace no diagnostica operaciones sin fallo.

#### Scenario: AC-08 Aviso para una operación OK
- **IF** el analista pide el diagnóstico de OP-0002
- **THEN** THE sistema SHALL mostrar "La operación no tiene un fallo para investigar", sin causa, eventos citados, recomendación ni evidencia de la recomendación

### Requirement: FR-06 Caso no cubierto
THE sistema SHALL avisar que el caso no está cubierto cuando FEAT-001 no puede diagnosticar una operación fallida, para no presentar una causa que esta versión no evalúa.

#### Scenario: AC-09 Aviso para un caso no cubierto
- **IF** el analista pide el diagnóstico de OP-0005
- **THEN** THE sistema SHALL mostrar "Caso no cubierto: esta versión todavía no lo diagnostica", sin causa, eventos citados, recomendación ni evidencia de la recomendación

### Requirement: NFR-01 Inicio con un comando
THE sistema SHALL iniciar en el equipo del analista con 1 solo comando, documentado en el README.

#### Scenario: AC-10 Primera ejecución
- **WHEN** una persona ejecuta en una copia nueva del proyecto el comando que indica el README, con los requisitos previos que el README enumera
- **THEN** THE sistema SHALL quedar disponible en la dirección local que indica el README, sin otro comando

### Requirement: NFR-02 Tiempo de respuesta
THE sistema SHALL responder la consulta del trace y el pedido de diagnóstico en 2 segundos o menos (p95), ejecutado en el equipo del analista.

#### Scenario: AC-11 Respuesta en 2 segundos
- **WHEN** se consulta el trace y se pide el diagnóstico de cada operación simulada 20 veces
- **THEN** THE sistema SHALL responder al menos el 95 % de los pedidos de cada tipo en 2 segundos o menos

### Requirement: NFR-03 Datos simulados
THE sistema SHALL usar 100 % de datos simulados y 0 datos personales reales.

#### Scenario: AC-12 Origen de los datos
- **WHILE** la aplicación está en uso
- **THEN** THE sistema SHALL mostrar solo las cinco operaciones simuladas, con 0 datos personales y 0 conexiones a bancos o proveedores, e indicar en la pantalla que los datos son simulados
