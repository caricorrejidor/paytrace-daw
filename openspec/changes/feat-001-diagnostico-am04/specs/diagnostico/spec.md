## ADDED Requirements

Términos (los de `PRD.md`):

- **Evento clave:** un rechazo en origen con código AM04, un rechazo del banco destino con código AC01 o un rechazo por timeout con código AB05.
- **Movimiento de dinero:** un débito en origen, una reversa del débito o una acreditación en destino.

### Requirement: FR-01 Causa AM04 con evidencia
THE sistema SHALL indicar la causa "fondos insuficientes" y citar por su ID el evento que la prueba, cuando el único evento clave de una operación fallida es un rechazo en origen con código AM04 y el trace no tiene movimientos de dinero.

#### Scenario: AC-01 Causa y evento citado
- **WHEN** se pide el diagnóstico de una operación fallida cuyo trace es orden enviada y rechazo en origen con código AM04
- **THEN** THE sistema SHALL devolver la causa "fondos insuficientes" y, como único evento citado, el ID de ese rechazo

### Requirement: FR-02 Recomendación AM04
THE sistema SHALL acompañar la causa "fondos insuficientes" con la recomendación del PRD y con la evidencia de la recomendación vacía.

#### Scenario: AC-02 Recomendación y evidencia vacía
- **WHEN** el diagnóstico de una operación tiene la causa "fondos insuficientes"
- **THEN** THE sistema SHALL devolver la recomendación "Avisar al cliente que no tenía saldo. No se debitó nada" y el campo evidencia de la recomendación presente y vacío

### Requirement: FR-03 Evidencia insuficiente
THE sistema SHALL responder "no concluyente", sin citar eventos, cuando el trace de una operación fallida no tiene ningún evento clave.

#### Scenario: AC-03 Operación fallida sin evento clave
- **IF** se pide el diagnóstico de una operación fallida cuyo trace no tiene ningún evento clave
- **THEN** THE sistema SHALL devolver la causa "no concluyente", los eventos citados vacíos, la recomendación "Pedir los logs del proveedor desde el último evento conocido" y la evidencia de la recomendación vacía

### Requirement: FR-04 Eventos clave en conflicto
THE sistema SHALL responder "no concluyente" y citar todos los eventos clave, en el orden del trace, cuando el trace de una operación fallida tiene más de uno, aunque tengan el mismo código.

#### Scenario: AC-04 Más de un evento clave
- **IF** se pide el diagnóstico de una operación fallida cuyo trace tiene dos eventos clave, de códigos iguales o distintos
- **THEN** THE sistema SHALL devolver la causa "no concluyente", exactamente los IDs de esos dos eventos como eventos citados, en el orden en que aparecen en el trace, la recomendación "Evidencia contradictoria: revisar manualmente los eventos citados" y la evidencia de la recomendación vacía

### Requirement: FR-05 AM04 contradicho por un movimiento de dinero
THE sistema SHALL responder "no concluyente" y citar el rechazo AM04 junto con los movimientos de dinero, en el orden del trace, cuando el único evento clave de una operación fallida es un AM04 y el trace tiene al menos un movimiento de dinero.

#### Scenario: AC-05 AM04 con débito, reversa o acreditación
- **IF** se pide el diagnóstico de una operación fallida cuyo único evento clave es un AM04 y cuyo trace tiene un débito en origen, una reversa del débito o una acreditación en destino
- **THEN** THE sistema SHALL devolver la causa "no concluyente", exactamente los IDs del rechazo AM04 y de cada movimiento de dinero como eventos citados, en el orden en que aparecen en el trace, la recomendación "Evidencia contradictoria: revisar manualmente los eventos citados" y la evidencia de la recomendación vacía

### Requirement: FR-06 Caso no cubierto
THE sistema SHALL informar un error explícito de caso no cubierto, sin diagnóstico, cuando la operación no es fallida o cuando su único evento clave tiene código AC01 o AB05.

#### Scenario: AC-06 Operación fuera del alcance
- **IF** se pide el diagnóstico de una operación OK, de una operación pendiente o de una operación fallida cuyo único evento clave tiene código AC01 o AB05
- **THEN** THE sistema SHALL informar el error "caso no cubierto" y no devolver causa, eventos citados, recomendación ni evidencia de la recomendación

### Requirement: NFR-01 Consistencia
THE sistema SHALL devolver el mismo resultado las 5 veces que se pide el diagnóstico de la misma operación, en el 100 % de las operaciones de prueba de este ticket.

#### Scenario: AC-07 Cinco pedidos iguales
- **WHEN** se pide 5 veces el diagnóstico de la misma operación
- **THEN** THE sistema SHALL devolver 5 resultados idénticos
