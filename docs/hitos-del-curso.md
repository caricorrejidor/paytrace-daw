# Hitos del curso

Dónde está el código de cada módulo del AI-First Builders Lab 2026 de MUG y cómo se versiona PayTrace. Lo
redactó la IA a partir de los repositorios, el 2027-01-02. No se reconstruyó ninguna versión histórica.

## Módulos

La columna **Certeza** separa lo que consta en los repositorios de lo que falta confirmar:

- **Confirmado:** consta el módulo y qué commit lo cierra.
- **Módulo confirmado:** consta a qué módulo corresponde, pero no qué commit se entregó.
- **Pendiente de confirmación:** hay más de un commit posible y falta que Carina lo confirme.

| Módulo | Repositorio | Commit | Fecha | Evidencia | Certeza |
|---|---|---|---|---|---|
| M1 | `paytrace` | [`a085aeb`](https://github.com/caricorrejidor/paytrace/commit/a085aeb0f7c862d14c92a7d3bb31ae9d097a8d39) | 2026-11-04 | El PRD dice "Entregable del Módulo 1". Se corrigió después en [`fcda89d`](https://github.com/caricorrejidor/paytrace/commit/fcda89d0a0ce5ea21d50311dadfaf615a4ba576e) y [`780c76a`](https://github.com/caricorrejidor/paytrace/commit/780c76afb2ccfe2d2f30a11423ccbdbe9f59ac08) | Módulo confirmado. Se cita la primera versión publicada |
| M2 | `paytrace-v1` | [`09fb111`](https://github.com/caricorrejidor/paytrace-v1/commit/09fb111f9c39f2504c48d4dcc0060254d9a322a5) | 2026-11-21 | El PRD dice "Entregable del Módulo 2" y el commit, "subir v1 del M2" | Módulo confirmado. Es el único commit y se subió como testigo |
| M3 | `paytrace-app` | [`68a7b8a`](https://github.com/caricorrejidor/paytrace-app/commit/68a7b8a1210521e17c3cce046853ef2dff8e8a63) o [`f170136`](https://github.com/caricorrejidor/paytrace-app/commit/f170136dacf2260846c00917bbe64bb20ab898d2) | 2026-11-12 o 2026-11-22 | Indirecta: `paytrace-sdd` menciona "la entrega del M3 (v2)" y el primero de estos commits, "la app v2" | **Pendiente de confirmación** |
| M4 | `paytrace-sdd` | [`687cf9e`](https://github.com/caricorrejidor/paytrace-sdd/commit/687cf9e55a1de7919edbbb68a5f535cdc189dc25) o [`68a84b2`](https://github.com/caricorrejidor/paytrace-sdd/commit/68a84b24aa61e6445a5cc0b24667af8e6a11a9a3) | 2026-11-23 o 2026-12-27 | El primer commit del repositorio dice "inicializar repo M4" | **Pendiente de confirmación** |
| M5 | `daw-mini`, privado | `3923bc6288ab76b008f83c55bd6f3f55fe578030` | 2026-12-24 | El README dice que es el repo de práctica del Módulo 5 | Módulo confirmado. El commit está en la rama del ejercicio, con su Pull Request abierto: no se integró en `main` |
| M6 | `paytrace-daw` | [`abed280`](https://github.com/caricorrejidor/paytrace-daw/commit/abed280d86c9944e51c8d577f5b8bb36e7762291) | 2026-12-30 | [Release `v0.1.0`](https://github.com/caricorrejidor/paytrace-daw/releases/tag/v0.1.0), "Entrega M6" | Confirmado |
| M7 | `paytrace-daw` | [`8f751a3`](https://github.com/caricorrejidor/paytrace-daw/commit/8f751a3eb5c27457b449d8996f24a589ac0b748b) | 2027-01-02 | [Release `curso-m7`](https://github.com/caricorrejidor/paytrace-daw/releases/tag/curso-m7), "Módulo 7 completo", con L13 ([PR #10](https://github.com/caricorrejidor/paytrace-daw/pull/10)). El cierre original, sin L13, es [`a24cddc`](https://github.com/caricorrejidor/paytrace-daw/commit/a24cddc2f6ce58052b39db7c40170026fb3e213c) ([PR #8](https://github.com/caricorrejidor/paytrace-daw/pull/8)) | Confirmado |

El repositorio del M5 es privado, así que su commit no tiene enlace.

## Dónde está lo del M6 y el M7

| Qué | Dónde |
|---|---|
| Aprendizajes y reflexiones | [M6](aprendizajes-m6.md) y [M7](aprendizajes-m7.md) |
| Requisitos, diseño, seguridad y verificación | [`docs/daw/`](daw/) y [`openspec/`](../openspec/) |
| Registros de cada ticket | [`daw/tickets/`](../daw/tickets/) |
| Pull Requests del M6 | [#1](https://github.com/caricorrejidor/paytrace-daw/pull/1), [#2](https://github.com/caricorrejidor/paytrace-daw/pull/2), [#3](https://github.com/caricorrejidor/paytrace-daw/pull/3), [#4](https://github.com/caricorrejidor/paytrace-daw/pull/4) y [#5](https://github.com/caricorrejidor/paytrace-daw/pull/5) |
| Pull Requests del M7 | [#6](https://github.com/caricorrejidor/paytrace-daw/pull/6), [#7](https://github.com/caricorrejidor/paytrace-daw/pull/7) y [#8](https://github.com/caricorrejidor/paytrace-daw/pull/8), hasta su cierre original. [#9](https://github.com/caricorrejidor/paytrace-daw/pull/9) y [#10](https://github.com/caricorrejidor/paytrace-daw/pull/10), hasta completarlo |
| Hallazgos y pendientes | [Mejoras futuras](mejoras-futuras.md) y [comentario del PR #8](https://github.com/caricorrejidor/paytrace-daw/pull/8#issuecomment-8288679525) |
| Cómo ejecutar PayTrace | El [`README.md`](../README.md) de cada versión |

## Versiones

Hay dos series de tags, para no mezclar el avance del curso con el del producto:

- **Producto, `vX.Y.Z`:** versionado semántico. `Y` sube con funciones nuevas y `Z`, con correcciones.
- **Curso, `curso-mN`:** marca el cierre de un módulo.

Un tag publicado no se mueve ni se reutiliza.

| Tag | Serie | Qué marca | Estado al 2027-01-02 |
|---|---|---|---|
| `v0.1.0` | Producto | Entrega del M6, en `abed280` | Publicado. Se conserva sin cambios |
| `curso-m7-base` | Curso | Cierre original del M7, en `a24cddc`, antes de L13 y de Docker | Publicado, con su [release](https://github.com/caricorrejidor/paytrace-daw/releases/tag/curso-m7-base) |
| `curso-m7` | Curso | M7 completo, en `8f751a3`, con L13 y el resumen integrador | Publicado, con su [release](https://github.com/caricorrejidor/paytrace-daw/releases/tag/curso-m7) |
| `v0.2.0` | Producto | Versión distribuible con Docker | Reservado. Todavía no existe |

Carina definió estos cuatro tags. Cada uno se crea solo cuando lo autoriza.

## Cómo recuperar un hito

Con el commit de la tabla de módulos. Por ejemplo, el M7 completo:

```bash
git clone https://github.com/caricorrejidor/paytrace-daw.git
cd paytrace-daw
git checkout 8f751a3eb5c27457b449d8996f24a589ac0b748b
```

Después, seguí el `README.md` de esa versión. Para volver a la actual: `git checkout main`.
