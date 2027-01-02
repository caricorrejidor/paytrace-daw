## ADDED Requirements

Términos: "controles actuales" son los ocho de FEAT-003 y FEAT-005. "Código funcional" es el de la API, el diagnóstico, los
datos simulados y la pantalla.

### Requirement: FR-01 Inicio en un contenedor
THE distribución SHALL iniciar PayTrace completo con un solo comando, sin herramientas de desarrollo instaladas en el equipo.

#### Scenario: AC-01 Aplicación disponible
- **WHEN** alguien ejecuta el comando documentado en un equipo con un programa de contenedores
- **THEN** THE distribución SHALL mostrar la pantalla, las 5 operaciones simuladas y el diagnóstico de OP-0001 en `http://127.0.0.1:8000`

#### Scenario: AC-02 Acceso solo local
- **WHILE** el contenedor está iniciado con el comando documentado
- **THEN** THE distribución SHALL aceptar conexiones solo en la dirección 127.0.0.1 del equipo

### Requirement: FR-02 Estado del contenedor
THE contenedor SHALL informar si la aplicación responde.

#### Scenario: AC-03 Aplicación sana
- **WHEN** la aplicación responde a la consulta de la lista de operaciones
- **THEN** THE contenedor SHALL informar el estado "healthy" en 60 segundos o menos desde su inicio

#### Scenario: AC-04 Aplicación sin respuesta
- **IF** la aplicación no responde a la consulta de la lista de operaciones
- **THEN** THE contenedor SHALL fallar su comprobación de estado

### Requirement: FR-03 Control automático del contenedor
THE sistema de controles SHALL construir el contenedor, iniciarlo y comprobarlo en cada Pull Request y en cada actualización de `main`.

#### Scenario: AC-05 Contenedor correcto
- **WHEN** el contenedor funciona y cumple las condiciones de seguridad y contenido
- **THEN** THE sistema de controles SHALL mostrar el control "Contenedor" como aprobado

#### Scenario: AC-06 Contenedor con problemas
- **IF** la aplicación no responde, un proceso corre como administrador o la imagen incluye un archivo no permitido
- **THEN** THE sistema de controles SHALL mostrar el control "Contenedor" como fallido, y el repositorio SHALL impedir la integración

### Requirement: FR-04 Publicación de una versión
THE sistema de controles SHALL publicar la imagen de una versión etiquetada solo cuando alguien lo pide.

#### Scenario: AC-07 Publicación pedida
- **WHEN** alguien pide publicar una etiqueta con formato `vX.Y.Z` que coincide con la versión del proyecto
- **THEN** THE sistema de controles SHALL comprobar el contenedor de ese código y publicar 1 imagen con esa versión

#### Scenario: AC-08 Publicación rechazada
- **IF** lo pedido no es una etiqueta con formato `vX.Y.Z`, o no coincide con la versión del proyecto
- **THEN** THE sistema de controles SHALL terminar con error y publicar 0 imágenes

### Requirement: FR-05 Licencias
THE proyecto SHALL declarar la licencia MIT para su código propio y conservar las licencias y atribuciones de terceros, en el repositorio y en la imagen.

#### Scenario: AC-09 Licencias completas
- **WHEN** alguien revisa el repositorio o el contenido de la imagen
- **THEN** THE proyecto SHALL mostrar la licencia MIT a nombre de Carina Correjidor, qué partes no cubre y el texto de licencia de cada componente de terceros incluido

### Requirement: FR-06 Documentación
THE documentación SHALL explicar cómo instalar, ejecutar y detener PayTrace en un contenedor, e informar el estado real de los hitos y pendientes.

#### Scenario: AC-10 Documentos actualizados
- **WHEN** alguien lee el README, el índice de hitos, los aprendizajes del M7 y las mejoras futuras
- **THEN** THE documentación SHALL mostrar los pasos del contenedor, el M7 como completo, `curso-m7` como publicado y el riesgo de ocultamiento de DAW como pendiente

### Requirement: NFR-01 Privilegios mínimos
THE contenedor SHALL correr con 0 procesos de administrador, 0 capacidades adicionales del sistema y 0 carpetas del sistema de archivos con escritura permitida.

#### Scenario: AC-11 Contenedor restringido
- **WHILE** el contenedor está iniciado con el comando documentado
- **THEN** THE contenedor SHALL tener 0 procesos de administrador y rechazar la escritura en su sistema de archivos

### Requirement: NFR-02 Contenido controlado
THE imagen SHALL incluir 0 archivos de credenciales, tests, historial o registros de DAW, y partir en el 100 % de los casos de imágenes base fijadas a una versión inmutable.

#### Scenario: AC-12 Archivo o base no permitidos
- **IF** la imagen incluye un archivo fuera de la lista permitida o usa una base sin versión inmutable
- **THEN** THE proyecto SHALL fallar en sus tests o en el control "Contenedor"

### Requirement: NFR-03 Comportamiento conservado
THE proyecto SHALL conservar los 8 controles actuales, 0 cambios en el código funcional y una cobertura mínima del 80 % en líneas, ramas y funciones.

#### Scenario: AC-13 Sin retrocesos
- **WHEN** corren todos los tests del proyecto
- **THEN** THE proyecto SHALL terminar con 0 tests fallidos, el código funcional sin cambios y la cobertura en 80 % o más
