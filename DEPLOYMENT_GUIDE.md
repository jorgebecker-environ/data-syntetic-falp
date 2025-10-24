# 🚀 Guía de Despliegue - Sistema de Datos Sintéticos Médicos

## 📋 Prerrequisitos

### Requisitos del Sistema
- **OS**: Windows 10/11, Linux, macOS
- **RAM**: Mínimo 4GB, recomendado 8GB
- **CPU**: 2 cores mínimo, 4 cores recomendado
- **Almacenamiento**: 10GB libres
- **Red**: Puerto 8000 y 8001 disponibles

### Software Requerido
- **Docker**: Versión 20.10+
- **Docker Compose**: Versión 2.0+
- **PowerShell**: 5.1+ (Windows) o Bash (Linux/macOS)

### Credenciales AWS
- Cuenta AWS con acceso a Bedrock
- Access Key ID y Secret Access Key
- Permisos para `bedrock:InvokeModel`

---

## 🔧 Instalación Paso a Paso

### 1. Clonar el Repositorio

```bash
git clone <repository-url>
cd project2
```

### 2. Configurar Variables de Entorno

**Windows:**
```powershell
Copy-Item env.example .env
notepad .env
```

**Linux/macOS:**
```bash
cp env.example .env
nano .env
```

**Configurar credenciales AWS:**
```env
# AWS Bedrock Configuration
BEDROCK_MODEL_ID=anthropic.claude-3-haiku-20240307-v1:0
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...

# Generation Parameters
GEN_TEMPERATURE=0.2
GEN_TOP_P=1.0
GEN_TOP_K=0
GEN_OUTPUT_DIR=outputs
PROMPTS_DIR=prompts

# ChromaDB Configuration
CHROMA_HOST=chromadb
CHROMA_PORT=8000
```

### 3. Crear Directorios Necesarios

```powershell
# Windows
New-Item -ItemType Directory -Force -Path "outputs"
New-Item -ItemType Directory -Force -Path "knowledge\guidelines"
New-Item -ItemType Directory -Force -Path "knowledge\manuals"
New-Item -ItemType Directory -Force -Path "knowledge\templates"

# Linux/macOS
mkdir -p outputs knowledge/guidelines knowledge/manuals knowledge/templates
```

### 4. Iniciar el Sistema

**Opción A: Script Automático (Recomendado)**
```powershell
# Windows
.\scripts\start.ps1

# Linux/macOS
chmod +x scripts/start.sh
./scripts/start.sh
```

**Opción B: Manual**
```bash
# Iniciar servicios
docker-compose up -d

# Verificar estado
docker-compose ps

# Ver logs
docker-compose logs -f
```

### 5. Verificar Instalación

```powershell
# Verificar API
Invoke-WebRequest -Uri "http://localhost:8000/opciones"

# Verificar ChromaDB
Invoke-WebRequest -Uri "http://localhost:8000/rag/stats"

# Verificar documentación
Start-Process "http://localhost:8000/docs"
```

---

## 🌐 Configuraciones de Despliegue

### Desarrollo Local

**Configuración mínima:**
```yaml
# docker-compose.override.yml
version: '3.8'
services:
  api:
    environment:
      - GEN_TEMPERATURE=0.8
      - GEN_TOP_P=0.9
    volumes:
      - ./src:/app/src  # Hot reload
```

### Producción

**Configuración optimizada:**
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  api:
    environment:
      - GEN_TEMPERATURE=0.2
      - GEN_TOP_P=1.0
    restart: always
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
        reservations:
          memory: 1G
          cpus: '0.5'
  
  chromadb:
    restart: always
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'
```

### Escalado Horizontal

**Múltiples instancias API:**
```yaml
# docker-compose.scale.yml
version: '3.8'
services:
  api:
    deploy:
      replicas: 3
    environment:
      - CHROMA_HOST=chromadb
      - CHROMA_PORT=8000
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - api
```

---

## 🔒 Configuración de Seguridad

### Variables de Entorno Seguras

**Usar archivos de secretos:**
```bash
# Crear archivo de secretos
echo "AWS_ACCESS_KEY_ID=AKIA..." > .env.secrets
echo "AWS_SECRET_ACCESS_KEY=..." >> .env.secrets

# Referenciar en docker-compose
services:
  api:
    env_file:
      - .env
      - .env.secrets
```

### Redes Aisladas

```yaml
# docker-compose.secure.yml
version: '3.8'
networks:
  medical_network:
    driver: bridge
    internal: true

services:
  api:
    networks:
      - medical_network
    ports:
      - "127.0.0.1:8000:8000"  # Solo localhost
  
  chromadb:
    networks:
      - medical_network
    # Sin puertos expuestos
```

### Certificados SSL

```yaml
# docker-compose.ssl.yml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./ssl/cert.pem:/etc/ssl/cert.pem
      - ./ssl/key.pem:/etc/ssl/key.pem
      - ./nginx-ssl.conf:/etc/nginx/nginx.conf
```

---

## 📊 Monitoreo y Logging

### Configuración de Logs

```yaml
# docker-compose.logging.yml
version: '3.8'
services:
  api:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
  
  chromadb:
    logging:
      driver: "json-file"
      options:
        max-size: "5m"
        max-file: "2"
```

### Métricas de Rendimiento

**Agregar Prometheus:**
```yaml
# docker-compose.monitoring.yml
version: '3.8'
services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

### Health Checks

```yaml
# docker-compose.health.yml
version: '3.8'
services:
  api:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/opciones"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
  
  chromadb:
    healthcheck:
      test: ["CMD", "wget", "--no-verbose", "--tries=1", "--spider", "http://localhost:8000/api/v1/heartbeat"]
      interval: 30s
      timeout: 10s
      retries: 3
```

---

## 🔄 Backup y Recuperación

### Backup de Datos

**Script de backup:**
```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups/$DATE"

mkdir -p $BACKUP_DIR

# Backup de outputs
cp -r outputs $BACKUP_DIR/

# Backup de knowledge
cp -r knowledge $BACKUP_DIR/

# Backup de ChromaDB
docker-compose exec chromadb tar -czf /tmp/chromadb_backup.tar.gz /chroma/chroma
docker cp $(docker-compose ps -q chromadb):/tmp/chromadb_backup.tar.gz $BACKUP_DIR/

echo "Backup completado en $BACKUP_DIR"
```

### Restauración

**Script de restauración:**
```bash
#!/bin/bash
# restore.sh

BACKUP_DIR=$1

if [ -z "$BACKUP_DIR" ]; then
    echo "Uso: ./restore.sh <directorio_backup>"
    exit 1
fi

# Restaurar outputs
cp -r $BACKUP_DIR/outputs ./

# Restaurar knowledge
cp -r $BACKUP_DIR/knowledge ./

# Restaurar ChromaDB
docker-compose stop chromadb
docker-compose run --rm chromadb tar -xzf /tmp/chromadb_backup.tar.gz -C /
docker-compose start chromadb

echo "Restauración completada desde $BACKUP_DIR"
```

---

## 🚨 Solución de Problemas

### Problemas Comunes

**1. Error de credenciales AWS:**
```bash
# Verificar credenciales
aws sts get-caller-identity

# Revisar variables de entorno
docker-compose exec api env | grep AWS
```

**2. Puerto ocupado:**
```bash
# Verificar puertos en uso
netstat -tulpn | grep :8000
netstat -tulpn | grep :8001

# Cambiar puertos en docker-compose.yml
ports:
  - "8001:8000"  # API en puerto 8001
  - "8002:8000"  # ChromaDB en puerto 8002
```

**3. Memoria insuficiente:**
```bash
# Verificar uso de memoria
docker stats

# Aumentar límites
services:
  api:
    deploy:
      resources:
        limits:
          memory: 4G
```

**4. ChromaDB no responde:**
```bash
# Reiniciar ChromaDB
docker-compose restart chromadb

# Verificar logs
docker-compose logs chromadb

# Limpiar datos corruptos
docker-compose down
docker volume rm project2_chroma_data
docker-compose up -d
```

### Comandos de Diagnóstico

```bash
# Estado general
docker-compose ps
docker-compose logs --tail=50

# Recursos del sistema
docker stats
df -h
free -h

# Conectividad de red
curl -f http://localhost:8000/opciones
curl -f http://localhost:8001/api/v1/heartbeat

# Verificar archivos generados
ls -la outputs/*/
```

---

## 📈 Optimización de Rendimiento

### Configuración de Recursos

**Para desarrollo:**
```yaml
services:
  api:
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
```

**Para producción:**
```yaml
services:
  api:
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2.0'
        reservations:
          memory: 2G
          cpus: '1.0'
```

### Optimización de ChromaDB

```yaml
services:
  chromadb:
    environment:
      - CHROMA_SERVER_HOST=0.0.0.0
      - CHROMA_SERVER_HTTP_PORT=8000
      - CHROMA_SERVER_CORS_ALLOW_ORIGINS=["http://localhost:8000"]
    volumes:
      - chroma_data:/chroma/chroma
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
```

### Caché de Modelos

```yaml
services:
  api:
    volumes:
      - model_cache:/root/.cache/torch/sentence_transformers
    environment:
      - TRANSFORMERS_CACHE=/root/.cache/torch/sentence_transformers

volumes:
  model_cache:
    driver: local
```

---

## 🔧 Mantenimiento

### Actualización del Sistema

```bash
# Detener servicios
docker-compose down

# Actualizar código
git pull origin main

# Reconstruir imágenes
docker-compose build --no-cache

# Iniciar servicios
docker-compose up -d
```

### Limpieza de Recursos

```bash
# Limpiar contenedores parados
docker container prune -f

# Limpiar imágenes no utilizadas
docker image prune -f

# Limpiar volúmenes no utilizados
docker volume prune -f

# Limpieza completa
docker system prune -a -f
```

### Actualización de Dependencias

```bash
# Actualizar requirements.txt
pip-compile requirements.in

# Reconstruir imagen
docker-compose build --no-cache api

# Reiniciar servicio
docker-compose restart api
```

---

## 📞 Soporte y Contacto

### Logs del Sistema
```bash
# Ver todos los logs
docker-compose logs -f

# Logs específicos
docker-compose logs -f api
docker-compose logs -f chromadb

# Logs con timestamps
docker-compose logs -f -t
```

### Información del Sistema
```bash
# Versión de Docker
docker --version
docker-compose --version

# Información de contenedores
docker-compose ps
docker inspect $(docker-compose ps -q api)

# Uso de recursos
docker stats --no-stream
```

### Documentación Adicional
- [Documentación Principal](DOCUMENTACION.md)
- [Referencia de API](API_REFERENCE.md)
- [README](README.md)

---

**Versión**: 1.0.0  
**Última actualización**: Octubre 2025  
**Compatibilidad**: Docker 20.10+, Docker Compose 2.0+
