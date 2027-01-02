## ADDED Requirements

Términos: "controles nuevos" son el de secretos y los dos de seguridad del código. "Controles actuales"
son los cinco de FEAT-003. "Credencial reconocible" es la que tiene el formato de un proveedor conocido por
GitHub.

### Requirement: FR-01 Bloqueo de credenciales
THE repositorio SHALL rechazar la publicación de una credencial reconocible antes de que quede en una rama.

#### Scenario: AC-01 Protección activa
- **WHILE** el repositorio es público
- **THEN** THE repositorio SHALL informar como activas la búsqueda de secretos y la protección contra su publicación

#### Scenario: AC-02 Publicación rechazada
- **IF** alguien intenta publicar un commit con una credencial reconocible
- **THEN** THE repositorio SHALL rechazar la publicación y dejar 0 ramas remotas con ese valor

### Requirement: FR-02 Búsqueda de secretos en cada cambio
THE sistema de controles SHALL buscar secretos en todo el historial en cada Pull Request, en cada actualización de `main` y una vez por semana.

#### Scenario: AC-03 Historial sin secretos
- **WHEN** corre el control de secretos sobre un historial que solo contiene huellas de archivos de los recibos de DAW
- **THEN** THE sistema de controles SHALL mostrar el control "Secretos" como aprobado, con 0 hallazgos

#### Scenario: AC-04 Secreto detectado
- **IF** un commit contiene un secreto, también cuando está dentro de un recibo de DAW
- **THEN** THE sistema de controles SHALL mostrar el control "Secretos" como fallido, sin escribir el valor en su registro

### Requirement: FR-03 Análisis de seguridad del código
THE sistema de controles SHALL analizar la seguridad del código Python y del código JavaScript/TypeScript en cada Pull Request, en cada actualización de `main` y una vez por semana.

#### Scenario: AC-05 Resultados publicados
- **WHEN** alguien abre o actualiza un Pull Request
- **THEN** THE sistema de controles SHALL publicar en el repositorio el resultado de los dos análisis, con 0 carpetas de código ejecutable excluidas

### Requirement: FR-04 Seguimiento de dependencias
THE repositorio SHALL avisar sobre dependencias vulnerables y proponer actualizaciones una vez por semana para Python, la pantalla y los componentes de los controles.

#### Scenario: AC-06 Avisos y propuestas activos
- **WHILE** el repositorio tiene dependencias registradas
- **THEN** THE repositorio SHALL informar como activos los avisos y las correcciones de seguridad, con una revisión semanal para cada uno de los tres grupos

### Requirement: FR-05 Integración condicionada
THE repositorio SHALL exigir los controles nuevos y los controles actuales para integrar un cambio en `main`.

#### Scenario: AC-07 Cambio inseguro
- **IF** uno de los ocho controles falla, o el análisis encuentra una alerta nueva de severidad alta o crítica
- **THEN** THE repositorio SHALL impedir la integración del Pull Request

### Requirement: FR-06 Documentación de la lección
THE documentación SHALL describir la lección 13 con su predicción, su evidencia y su revisión, e indicar qué versiones del curso están publicadas.

#### Scenario: AC-08 Documentos actualizados
- **WHEN** alguien lee los aprendizajes del M7 y el índice de hitos
- **THEN** THE documentación SHALL mostrar la sección L13 con enlaces a su evidencia, la reflexión atribuida a Carina y `curso-m7-base` como publicado

### Requirement: NFR-01 Permisos mínimos
THE sistema de controles SHALL usar 0 secretos propios, el 100 % de sus componentes externos fijados a una versión inmutable y 1 solo permiso de escritura: publicar los resultados del análisis de código.

#### Scenario: AC-09 Permiso o componente no autorizado
- **IF** un control nuevo pide otro permiso de escritura, un secreto o un componente sin versión inmutable
- **THEN** THE proyecto SHALL fallar en sus tests y nombrar la diferencia

### Requirement: NFR-02 Controles actuales conservados
THE proyecto SHALL conservar los 5 controles actuales y una cobertura mínima del 80 % en líneas, ramas y funciones.

#### Scenario: AC-10 Sin retrocesos
- **WHEN** corren todos los tests del proyecto
- **THEN** THE proyecto SHALL terminar con 0 tests fallidos, los 5 controles actuales sin cambios y la cobertura en 80 % o más
