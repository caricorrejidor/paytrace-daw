## ADDED Requirements

Términos: "controles" son los cinco de FR-02. "Resultado" es aprobado o fallido.

### Requirement: FR-01 Ejecución automática
THE sistema de controles SHALL ejecutar todos los controles en cada Pull Request y en cada actualización de `main`, sin que una persona los inicie.

#### Scenario: AC-01 Resultados visibles en el Pull Request
- **WHEN** alguien abre o actualiza un Pull Request
- **THEN** THE sistema de controles SHALL mostrar en ese Pull Request el resultado de cada control, con un nombre fijo que no cambia entre ejecuciones

### Requirement: FR-02 Controles de calidad
THE sistema de controles SHALL verificar los tests del servidor y de la pantalla, la cobertura mínima del 80 %, el estilo, los tipos y la compilación de producción.

#### Scenario: AC-02 Test fallido
- **IF** un test del servidor o de la pantalla falla
- **THEN** THE sistema de controles SHALL mostrar como fallido el control de tests correspondiente e identificar el test en su registro

#### Scenario: AC-03 Otro defecto detectable
- **IF** la cobertura de líneas, ramas o funciones de una de las dos partes es menor al 80 %, o hay un error de estilo, de tipos o de compilación
- **THEN** THE sistema de controles SHALL mostrar como fallido el control correspondiente

### Requirement: FR-03 Repetición local
THE proyecto SHALL ofrecer un solo comando local que ejecute los tests del servidor y de la pantalla y reúna su cobertura en una única medición.

#### Scenario: AC-04 Resultado conjunto
- **WHEN** quien desarrolla ejecuta el comando de tests
- **THEN** THE proyecto SHALL ejecutar las dos partes, terminar con error si alguna falla y dejar una única medición con los archivos de ambas

### Requirement: NFR-01 Instalación reproducible
THE sistema de controles SHALL instalar el 100 % de las dependencias con las versiones exactas registradas en el repositorio.

#### Scenario: AC-05 Dependencias desactualizadas
- **IF** las dependencias declaradas no coinciden con las versiones registradas
- **THEN** THE sistema de controles SHALL terminar como fallido antes de ejecutar los tests, con 0 dependencias instaladas fuera de las registradas

### Requirement: NFR-02 Tiempo acotado
THE sistema de controles SHALL terminar cada control en 10 minutos o menos.

#### Scenario: AC-06 Control detenido por tiempo
- **IF** un control supera los 10 minutos
- **THEN** THE sistema de controles SHALL detenerlo y mostrarlo como no aprobado

### Requirement: NFR-03 Permisos mínimos
THE sistema de controles SHALL funcionar con permiso de solo lectura sobre el contenido del repositorio, 0 secretos propios y el 100 % de sus componentes externos fijados a una versión inmutable.

#### Scenario: AC-07 Ejecución sin privilegios
- **WHILE** se ejecutan los controles
- **THEN** THE sistema de controles SHALL tener 0 permisos de escritura sobre el repositorio y 0 secretos configurados
