# Threat model FIX-002: completar la documentación de cierre del M7

| Field | Value |
|-------|-------|
| Ticket | FIX-002 |
| Spec | docs/daw/specs/spec-FIX-002.md |
| Tier | FIX |
| Date | 2027-01-01 |

## Components

| Component | Source in the spec |
|---|---|
| `docs/aprendizajes-m7.md` | Block 1, pasos 1, 2 y 4 |
| `docs/mejoras-futuras.md` | Block 1, paso 3 |

## Trust boundaries

- Registro local de DAW (`.daw-journal.jsonl`, ignorado por Git) → repositorio público: pasan solo fechas y commits.
- Computadora de desarrollo → GitHub: se publican los dos documentos.

## STRIDE analysis

### `docs/aprendizajes-m7.md`
- **Spoofing:** el documento podría presentar como revisión humana algo que hizo la IA. La sección nueva indica quién ejecutó cada cierre y quién lo autorizó (R-02).
- **Tampering:** una copia imprecisa cambiaría las palabras de Carina; el control compara los cinco textos con los aprobados (R-01).
- **Repudiation:** cada cierre enlaza el comentario publicado, que conserva el evento original y su SHA-256.
- **Information Disclosure:** el registro local tiene datos que no corresponde publicar; no se copian sus líneas (R-03).
- **Denial of Service:** la aplicación no lee este archivo.
- **Elevation of Privilege:** no es ejecutable ni otorga permisos.

### `docs/mejoras-futuras.md`
- **Spoofing:** la fila cita su origen, H-1 de FEAT-003, para no atribuir el hallazgo a otra revisión.
- **Tampering:** un cambio posterior queda en el historial de Git y pasa por un Pull Request.
- **Repudiation:** el origen se puede consultar en `docs/daw/reports/verify-FEAT-003.md`.
- **Information Disclosure:** describe una debilidad del CI que ya es pública en ese informe y en la sección L5. Aprovecharla exige cambiar el código en un Pull Request, donde se ve en el diff.
- **Denial of Service:** la aplicación no lee este archivo.
- **Elevation of Privilege:** no es ejecutable ni otorga permisos.

## Data classification

| Data | Class | At rest | In transit |
|---|---|---|---|
| Reflexiones, fechas, commits y enlaces | public | Versionados en Git | HTTPS hacia GitHub |

## Risks and mitigations

| ID | Risk | STRIDE | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R-01 | Alterar el texto de una reflexión al copiarlo | T | M | M | Comparación de los cinco textos con los aprobados antes del commit |
| R-02 | Presentar un control técnico o una autorización como revisión humana | S | M | M | La sección de cierres separa lo que ejecutó la IA de lo que autorizó Carina |
| R-03 | Publicar un dato personal del registro local | I | L | M | Se copian solo fechas y commits; se revisa el diff con una búsqueda de correos y credenciales |

## Supply chain

No se agregan dependencias ni se ejecuta código de terceros.

## Availability

La aplicación no lee ninguno de estos archivos, así que no hay vectores de denegación de servicio.
