# Change FEAT-006: Distribuir PayTrace con Docker y licencia MIT (v0.2.0)

| Field | Value |
|-------|-------|
| Ticket | FEAT-006 |
| Tracker | none |
| Date | 2027-01-02 |
| Define loops | 0 |
| Loops since last human decision | 0 |

## Why
Para usar PayTrace hay que instalar las herramientas de desarrollo de sus dos partes, en versiones precisas. Quien solo
quiere probarlo no debería necesitarlas. Además, el código propio no tiene licencia, así que nadie sabe en qué condiciones
puede usarlo, y los documentos del curso todavía dan el M7 por incompleto.

## Goals
- Iniciar PayTrace con un solo comando, sin instalar las herramientas de desarrollo.
- Que cada cambio compruebe que el contenedor funciona.
- Definir la licencia del código propio y conservar las de terceros.
- Dejar lista la versión 0.2.0, para publicarla cuando Carina lo autorice.

## What Changes
- PayTrace se puede ejecutar en un contenedor, accesible solo desde el equipo que lo inicia.
- El contenedor informa si la aplicación responde.
- Un control nuevo, "Contenedor", prueba el contenedor en cada Pull Request.
- Una versión etiquetada se puede publicar como imagen, solo cuando alguien lo pide.
- El código propio pasa a tener licencia MIT.
- El README explica cómo instalar y ejecutar PayTrace con contenedores. El inicio actual se conserva.
- El índice de hitos y los aprendizajes informan el M7 como completo, y el riesgo de ocultamiento de DAW se suma a las mejoras futuras.

### Tamaño del ticket
Son 13 criterios, más que los siete que DAW sugiere. Carina pidió un único ticket el 2027-01-02 y aprobó el plan con tres
bloques: la imagen, su control y su documentación se evalúan juntos.

## Out of Scope
- Crear el tag `v0.2.0`, su release o publicar la imagen: se hace después del merge, con autorización de Carina.
- Cambios en la lógica, la API o la pantalla de PayTrace.
- Corregir DAW, A2, A9 o cualquier otra mejora pendiente.
- Despliegue en la nube, orquestadores, HTTPS, firma de imágenes y procesadores que no sean `linux/amd64`.
- El módulo 8 del curso.

## Dependencies
- FEAT-003: los controles de cada Pull Request y la regla de `main`.
- FEAT-005: los controles de seguridad y el seguimiento de dependencias.
- El registro de paquetes de GitHub, para publicar la imagen.
- Un programa de contenedores en el equipo de quien ejecuta PayTrace.

## Risks and Mitigations
- La imagen incluye archivos privados o de desarrollo: solo se copia lo que figura en una lista permitida, y el control nuevo lo comprueba.
- La imagen se publica como pública sin querer, y GitHub no permite volver atrás: se publica con autorización y se comprueba que no se pueda descargar sin iniciar sesión.
- Una imagen base cambia o queda vieja: se fija a una versión inmutable y se revisa cada semana.
- Un control obligatorio nuevo bloquea todo por error: se exige recién después de verlo en verde.
- La publicación no se puede probar antes del merge: los tests comprueban su definición, y el límite queda documentado.
- La licencia MIT se interpreta como válida para todo: las atribuciones dicen qué cubre y qué no.

## Impact
- Affected specs: distribucion (nueva)
