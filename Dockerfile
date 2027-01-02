# Compila la pantalla y reúne las licencias de lo que queda dentro de ella.
FROM node:22.23.4-trixie-slim@sha256:be1e2a3dc2c4fd68cdfadad2a696a280e0d2749098bee509230174d72fb768c6 AS pantalla
WORKDIR /pantalla
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts
COPY frontend/index.html frontend/tsconfig.json frontend/vite.config.ts ./
COPY frontend/src/ src/
RUN npm run build
RUN mkdir licencias && cd node_modules && cp --parents \
    react/LICENSE react-dom/LICENSE scheduler/LICENSE vite/LICENSE.md \
    rolldown/LICENSE rolldown/THIRD-PARTY-LICENSE ../licencias/

FROM ghcr.io/astral-sh/uv:0.13.6@sha256:af22a52f5eafef3d78e551599d405c02df61919d18028f0cea8eda93bc9986d0 AS uv

FROM python:3.12.16-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76 AS base

# Reúne en /app todo lo que lleva la imagen.
FROM base AS servidor
COPY --from=uv /uv /usr/local/bin/uv
# Fuera de /app, para que los archivos de instalación no lleguen a la imagen.
WORKDIR /construccion
COPY pyproject.toml uv.lock ./
ENV UV_PROJECT_ENVIRONMENT=/app/.venv UV_PYTHON_DOWNLOADS=never UV_COMPILE_BYTECODE=1
RUN uv sync --locked --no-dev
WORKDIR /app
COPY app/ app/
COPY --from=pantalla /pantalla/dist/ frontend/dist/
COPY LICENSE THIRD_PARTY_NOTICES.md ./
COPY --from=pantalla /pantalla/licencias/ licenses/
COPY frontend/src/fuentes/LICENSE-ibm-plex-sans.txt \
    frontend/src/fuentes/LICENSE-ibm-plex-mono.txt licenses/ibm-plex/
# Los permisos copiados dependen del equipo que clonó el repositorio.
RUN chmod -R a+rX,go-w /app

FROM base
COPY --from=servidor /app /app
WORKDIR /app
# Un usuario sin nombre ni permisos: crearlo cambiaría archivos del sistema.
USER 10001:10001
EXPOSE 8000
# http.client ignora los proxies configurados en el equipo.
HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD ["python", "-c", \
    "from http.client import HTTPConnection; c = HTTPConnection('127.0.0.1', 8000, timeout=2); c.request('GET', '/api/operaciones'); raise SystemExit(c.getresponse().status != 200)"]
CMD [".venv/bin/python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
