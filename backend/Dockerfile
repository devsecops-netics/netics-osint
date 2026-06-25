FROM python:3.11-slim

WORKDIR /app

# dependencias del sistema — solo lo necesario
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# instalar dependencias Python primero (capa cacheada)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copiar código fuente
COPY app/ ./app/

# usuario sin privilegios
RUN useradd -m -u 1001 netics
USER netics

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1
