# Changelog

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [Unreleased]

### Added

- [FEAT-001] Diagnóstico de transferencias rechazadas por fondos insuficientes (AM04), con la causa, los eventos citados y la recomendación.
- [FEAT-002] Pantalla web para consultar transferencias simuladas por ID o desde una lista, ver su recorrido y pedir el diagnóstico con la evidencia señalada. Se inicia con un solo comando.
- [FEAT-003] Controles automáticos en cada Pull Request con GitHub Actions: tests y cobertura del servidor y de la pantalla, estilo, tipos y compilación. Un solo comando corre los tests de las dos partes.
- [FEAT-004] Bandeja de investigación: la lista muestra la fecha de inicio, el último evento, los códigos de motivo del recorrido y el estado, con filtros por estado y por código, y orden por inicio o por ID. Si la lista llega con un formato inválido, se ve un mensaje de error en lugar de una pantalla en blanco.
- [FEAT-005] Controles de seguridad del repositorio: Gitleaks busca credenciales en el historial, CodeQL analiza el código y Dependabot propone actualizaciones semanales. En GitHub quedan activos Secret Scanning, Push Protection y los avisos de dependencias. La evidencia está en la sección L13 de `docs/aprendizajes-m7.md`.

### Fixed

- [FIX-001] Licencia y aviso originales de DAW, y atribuciones de DAW e IBM Plex en `THIRD_PARTY_NOTICES.md`. `.gitignore` ahora excluye archivos `.env` y claves privadas, y permite `.env.example`.
- [FIX-002] Documentación de cierre del M7: reflexiones de las lecciones 3, 5, 7, 9 y 11, registros de cierre de FEAT-003 y FEAT-004, y la mejora pendiente del CI en `docs/mejoras-futuras.md`.
- [FIX-003] Resumen integrador del M7 en `docs/aprendizajes-m7.md` e índice de los hitos del curso en `docs/hitos-del-curso.md`, con la estrategia de versiones. Un test comprueba los temas, los módulos y los enlaces internos.
