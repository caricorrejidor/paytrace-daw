# ADR-001: Frontend React compilado y servido por FastAPI

| Field | Value |
|-------|-------|
| Date | 2026-12-28 |
| Ticket | FEAT-002 |
| Status | Accepted |

## Context
FEAT-002 le da a PayTrace su primera pantalla. El stack de `AGENTS.md` definía FastAPI, pero ningún
frontend, y la aplicación se inicia en el equipo del analista con un solo comando.

## Options considered

### Option 1: HTML, CSS y JavaScript sin compilar
- **Pros:** ninguna dependencia de frontend; no requiere Node.
- **Cons:** el estado de la pantalla (consulta, trace, diagnóstico, avisos) se maneja a mano, sin tipos.

### Option 2: React + TypeScript + Vite, compilado y servido por FastAPI
- **Pros:** componentes y tipos; un solo proceso, una sola dirección local y sin CORS.
- **Cons:** suma Node y dependencias npm; hay que compilar antes de iniciar.

### Option 3: React + TypeScript + Vite con su propio servidor
- **Pros:** recarga automática durante el desarrollo.
- **Cons:** dos procesos y dos puertos para usar la aplicación, además de un proxy o CORS.

## Decision
Se eligió la opción 2. La usuaria definió React + TypeScript + Vite para el frontend y FastAPI para el
backend, y pidió una arquitectura sencilla con un solo comando de inicio. Servir los archivos
compilados desde FastAPI cumplió las dos cosas con un único proceso.

## Consequences
- El frontend vive en `frontend/`, separado de `app/`, y solo conoce la API.
- El comando de inicio instala, compila y levanta el servidor cada vez: tarda unos segundos más. La
  primera vez necesita internet; después usa la caché de npm mientras esté disponible.
- Node pasó a ser un requisito previo, junto con uv.
- Un cambio visual se ve después de volver a compilar.
