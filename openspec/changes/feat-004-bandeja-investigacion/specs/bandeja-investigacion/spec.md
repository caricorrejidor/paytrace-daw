## ADDED Requirements

Términos: los de `PRD.md`. "Bandeja" es la lista de transferencias simuladas. Los datos esperados de
OP-0001 a OP-0005 están en `proposal.md`.

### Requirement: FR-01 Datos de cada transferencia
THE sistema SHALL mostrar en la bandeja, por cada transferencia, su ID, estado, fecha y hora de inicio, último evento y códigos de motivo del recorrido, para que el analista elija cuál investigar.

#### Scenario: AC-01 Datos de las cinco transferencias
- **WHEN** el analista abre la aplicación
- **THEN** THE sistema SHALL mostrar las cinco transferencias con los valores de la tabla "Datos esperados" y sin ninguna causa

#### Scenario: AC-02 Varios códigos o ninguno
- **IF** el trace de una transferencia tiene más de un código de motivo distinto o no tiene ninguno
- **THEN** THE sistema SHALL mostrar cada código distinto una sola vez, en el orden del trace, o "Sin código"

#### Scenario: AC-12 Qué representa cada dato
- **WHEN** la bandeja muestra OP-0005, cuyo último evento es una reversa posterior al rechazo con código AC01
- **THEN** THE sistema SHALL rotular la fecha como "Inicio", el evento como "Último evento" y el código como "Códigos en el recorrido", en todos los anchos de pantalla

### Requirement: FR-02 Filtro por estado
THE sistema SHALL mostrar solo las transferencias del estado que elige el analista.

#### Scenario: AC-03 Filtrar por estado
- **WHEN** el analista elige el estado "OK"
- **THEN** THE sistema SHALL mostrar solo OP-0002 e indicar que muestra 1 de 5

### Requirement: FR-03 Filtro por código de motivo
THE sistema SHALL mostrar solo las transferencias cuyo trace contiene el código de motivo que elige el analista.

#### Scenario: AC-04 Filtrar por código
- **WHEN** el analista elige el código "AM04"
- **THEN** THE sistema SHALL mostrar solo OP-0001 y OP-0003

#### Scenario: AC-05 Filtros combinados sin resultados
- **IF** el analista elige el estado "OK" y el código "AM04"
- **THEN** THE sistema SHALL mostrar "Ninguna operación coincide con los filtros" y una opción para quitar los filtros que vuelve a mostrar las cinco

### Requirement: FR-04 Orden de la bandeja
THE sistema SHALL ordenar la bandeja según el criterio que elige el analista: inicio más reciente primero, inicio más antiguo primero o ID.

#### Scenario: AC-06 Cambiar el orden
- **WHEN** el analista elige "Inicio más antiguo primero"
- **THEN** THE sistema SHALL mostrar las transferencias del inicio más antiguo al más reciente, comparadas como instantes aunque tengan distinta zona horaria

#### Scenario: AC-07 Orden inicial y empates
- **WHEN** el analista abre la aplicación
- **THEN** THE sistema SHALL mostrar primero la transferencia con el inicio más reciente y ordenar por ID las que tienen el mismo inicio

### Requirement: FR-05 Búsqueda por ID con filtros activos
THE sistema SHALL buscar por ID entre todas las transferencias, sin importar los filtros elegidos.

#### Scenario: AC-08 Buscar una transferencia que el filtro oculta
- **IF** el analista filtra por el estado "OK" y busca "OP-0001"
- **THEN** THE sistema SHALL mostrar la transferencia OP-0001 y conservar el filtro elegido

### Requirement: FR-06 Continuidad al volver
THE sistema SHALL conservar los filtros y el orden cuando el analista vuelve de una transferencia a la bandeja.

#### Scenario: AC-09 Volver a la bandeja
- **WHEN** el analista filtra por "AM04", abre OP-0001 y vuelve
- **THEN** THE sistema SHALL mostrar la bandeja filtrada por "AM04", con OP-0001 y OP-0003

### Requirement: FR-07 Datos de la lista con otro formato
THE sistema SHALL comprobar que los datos recibidos de la lista tienen el formato esperado antes de mostrarlos: un ID y un estado en texto, una fecha de inicio válida o ausente, un último evento en texto o ausente y una lista de códigos en texto.

#### Scenario: AC-13 Respuesta inválida
- **IF** la respuesta de la lista no es una lista de transferencias, o al menos una transferencia no tiene el formato esperado
- **THEN** THE sistema SHALL mostrar "No se pudo completar la consulta. Intentá de nuevo. Recargá la página para volver a cargar la lista", sin mostrar ninguna transferencia ni filtro, y mantener disponible la búsqueda por ID

#### Scenario: AC-14 Valores desconocidos
- **WHEN** la lista trae un estado, un tipo de evento o un código de motivo que la pantalla no conoce, con el formato esperado
- **THEN** THE sistema SHALL mostrar la transferencia con esos valores, sin ningún mensaje de error

### Requirement: NFR-01 Tiempo de respuesta
THE sistema SHALL responder el pedido de la bandeja en 2 segundos o menos (p95), ejecutado en el equipo del analista.

#### Scenario: AC-10 Respuesta en 2 segundos
- **WHEN** se pide la bandeja 100 veces
- **THEN** THE sistema SHALL responder al menos 95 de esos pedidos en 2 segundos o menos

### Requirement: NFR-02 Datos simulados
THE sistema SHALL usar 100 % de datos simulados y 0 datos personales reales.

#### Scenario: AC-11 Sin datos nuevos
- **WHEN** el analista abre la bandeja
- **THEN** THE sistema SHALL mostrar solo datos de las cinco transferencias simuladas existentes y el rótulo "Datos simulados: ninguna operación ni persona es real"
