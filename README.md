# 🏥 Generador de Datos Sintéticos Médicos

Sistema completo para generar datos sintéticos médicos usando AWS Bedrock (Claude 3 Haiku) con integración RAG y base de datos vectorial ChromaDB.

## 📚 Documentación

- **[Documentación Completa](DOCUMENTACION.md)** - Guía detallada del sistema
- **[Referencia de API](API_REFERENCE.md)** - Endpoints y ejemplos de uso  
- **[Guía de Despliegue](DEPLOYMENT_GUIDE.md)** - Instalación y configuración

### Requisitos
- Python 3.10+
- Cuenta AWS con acceso a Bedrock
- Credenciales AWS configuradas (perfil o variables de entorno)

### Instalación (CLI local)
```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Docker Compose (Recomendado)
Sistema completo con API + Base de datos vectorial separada:

```powershell
# 1. Configurar variables de entorno
Copy-Item env.example .env
# Editar .env con tus credenciales AWS

# 2. Iniciar sistema completo
.\scripts\start.ps1

# O manualmente:
docker-compose up -d
```

**Servicios:**
- **API**: http://localhost:8000 (FastAPI + RAG)
- **ChromaDB**: http://localhost:8001 (Base de datos vectorial)
- **Documentación**: http://localhost:8000/docs

### Docker Simple (Desarrollo)
Un solo contenedor con BD local:

```powershell
# Configurar para desarrollo local
$env:CHROMA_HOST="localhost"
$env:CHROMA_PORT="8000"

docker build -t datos-sinteticos:api .
docker run --rm -p 8000:8000 -v ${PWD}\outputs:/app/outputs -v ${PWD}\src:/app/src -v ${PWD}\knowledge:/app/knowledge --env-file .env datos-sinteticos:api
```

### Desarrollo Local (sin Docker)
```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

### Endpoints API:
- **GET** `/opciones` → Lista elecciones disponibles
- **POST** `/generate` → Genera datos sintéticos
- **GET** `/rag/stats` → Estadísticas de BD vectorial
- **POST** `/rag/search` → Busca en BD vectorial
- **GET** `/docs` → Documentación Swagger

### Gestión de PDFs:
1. **Subir PDFs**: Coloca archivos en `knowledge/guidelines/` o `knowledge/manuals/`
2. **Procesamiento automático**: Al iniciar el sistema, se indexan automáticamente
3. **Reinicializar BD**: `docker-compose exec api python scripts/init-db.py`

Ejemplo POST (JSON body):
```json
{
  "eleccion": "mama",
  "n": 1,
  "temperature": 0.9,
  "top_p": 0.93,
  "top_k": 80,
  "pretty": true,
  "out_dir": "outputs"
}
```

Ejemplo con curl (PowerShell):
```powershell
curl -X POST http://localhost:8000/generate `
  -H "Content-Type: application/json" `
  -d '{
    "eleccion":"mama",
    "n":1,
    "temperature":0.85,
    "top_p":0.93,
    "top_k":80,
    "pretty":true,
    "out_dir":"outputs"
  }' --output mama.json
```

### Prompts y elecciones
- `prompts/mapping.json` mapea elecciones a archivos de prompt.
- Añade nuevos `.txt` y actualiza el mapeo para ampliar coberturas.

### CLI (opcional)
Sigue disponible el CLI con auto-nombrado y flags de variabilidad.
