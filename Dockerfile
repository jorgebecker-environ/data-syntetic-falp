# Imagen base ligera de Python
FROM python:3.11-slim

# Evita archivos .pyc y habilita stdout inmediato
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Directorio de la app
WORKDIR /app

# Instalar dependencias del sistema mínimas
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Archivos de dependencias primero (mejor cache)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código y prompts
COPY src ./src
COPY prompts ./prompts
COPY knowledge ./knowledge
COPY README.md ./

# Crear directorio para base de datos vectorial
RUN mkdir -p /app/knowledge/vector_db

# Exponer API en 8000 y entrypoint uvicorn con hot reload
EXPOSE 8000
ENTRYPOINT ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

