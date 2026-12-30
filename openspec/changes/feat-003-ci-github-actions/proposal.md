# Change FEAT-003: Integración continua en GitHub Actions

| Field | Value |
|-------|-------|
| Ticket | FEAT-003 |
| Tracker | none |
| Date | 2026-12-30 |
| Define loops | 0 |
| Loops since last human decision | 0 |

## Why
Hoy los tests y la compilación de PayTrace solo corren en el equipo de quien desarrolla. Un Pull
Request se integra confiando en un informe local, y ningún control de estilo está configurado. Si
ese informe está equivocado o incompleto, el defecto llega a `main` sin que nadie lo note.

## Goals
- Que cada Pull Request muestre el resultado de los controles sin depender de un informe local.
- Que un defecto detectable por los controles se vea antes de integrar el cambio.
- Que quien desarrolla pueda repetir los mismos controles en su equipo.

## What Changes
- Cada Pull Request muestra, uno por uno, el resultado de los controles de calidad.
- Los controles son: tests del servidor y de la pantalla, cobertura mínima, estilo, tipos y compilación.
- Cada actualización de `main` vuelve a ejecutar los mismos controles.
- Quien desarrolla ejecuta todos los tests con un solo comando y obtiene una única medición de cobertura.

### Origen de los requisitos

| Requisito | Origen |
|---|---|
| FR-01, FR-02, NFR-01 | Consigna de la lección 5 del M7, según el resumen de la usuaria |
| FR-01, FR-02 | Predicción de la usuaria del 2026-12-30: detectar tests fallidos, errores de compilación, de lint y de tipos, y cobertura insuficiente, en GitHub y sin depender de un informe local |
| FR-03 | Pedido de la usuaria: que DAW ejecute los tests con su configuración oficial |
| NFR-02, NFR-03 | Decisión de este ticket, dentro de la autorización técnica de la usuaria |

El resumen de la lección no reproduce el texto original del curso.

## Out of Scope
- Impedir la integración de un Pull Request con controles fallidos: se configura después, con la protección de `main` (lección 7).
- Análisis de seguridad, búsqueda de secretos y actualización automática de dependencias (lección 13).
- Publicar o desplegar la aplicación.
- Cambiar el comportamiento de PayTrace para el analista.
- Controlar los requisitos de DAW en cada Pull Request.

## Dependencies
- GitHub, como servicio donde corren los controles. El repositorio es público y no tiene costo.
- Los tests existentes de FEAT-001, FEAT-002 y FIX-001.

## Risks and Mitigations
- Un control da resultados distintos en el equipo local y en GitHub: NFR-01 fija las mismas versiones de dependencias en los dos lugares.
- Un componente externo de los controles cambia y ejecuta código no revisado: NFR-03 exige versiones inmutables y permisos de solo lectura.
- Los controles pasan aunque no ejecuten nada: se demuestra con una ejecución fallida provocada a propósito y luego restaurada.

## Impact
- Affected specs: integracion-continua (nueva)
