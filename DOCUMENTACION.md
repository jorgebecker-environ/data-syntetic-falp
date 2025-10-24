# 📋 Documentación del Sistema de Generación de Datos Sintéticos Médicos

## 🎯 Descripción General

Sistema completo para la generación de datos sintéticos médicos utilizando AWS Bedrock (Claude 3 Haiku) con integración de RAG (Retrieval-Augmented Generation) y base de datos vectorial ChromaDB. El sistema está diseñado para generar casos clínicos realistas de cáncer de próstata y mama siguiendo formularios REDCap específicos.

## 🏗️ Arquitectura del Sistema

```
┌─────────────────┐    ┌─────────────────┐
│   Contenedor    │    │   Contenedor    │
│      API        │    │   ChromaDB      │
│  (Puerto 8000)  │◄──►│  (Puerto 8001)  │
│                 │    │                 │
│  - FastAPI      │    │  - Base de      │
│  - RAG System   │    │    datos        │
│  - Generación   │    │  - Embeddings   │
│  - Validación   │    │  - Persistencia │
└─────────────────┘    └─────────────────┘
```

## 📁 Estructura del Proyecto

```
project2/
├── src/                          # Código fuente Python
│   ├── api.py                    # API FastAPI
│   ├── bedrock_client.py         # Cliente AWS Bedrock
│   ├── cli.py                    # Interfaz de línea de comandos
│   ├── generator.py              # Lógica de generación
│   ├── rag_system.py             # Sistema RAG con ChromaDB
│   └── db_init.py                # Inicializador de BD vectorial
├── prompts/                      # Prompts de generación
│   ├── mapping.json              # Mapeo de tipos de caso
│   ├── prompt-solicitud-prostata-aws.txt
│   └── prompt-solicitud-mama-aws.txt
├── knowledge/                    # Base de conocimiento
│   ├── guidelines/               # Guías clínicas (PDFs)
│   ├── manuals/                  # Manuales médicos (PDFs)
│   └── templates/                # Templates JSON
├── outputs/                      # Casos generados
│   ├── prostata/                 # Casos de cáncer de próstata
│   └── mama/                     # Casos de cáncer de mama
├── scripts/                      # Scripts de utilidad
│   ├── start.ps1                 # Script de inicio (Windows)
│   └── init-db.py                # Inicializador de BD
├── docker-compose.yml            # Orquestación de servicios
├── Dockerfile                    # Imagen de la API
├── requirements.txt              # Dependencias Python
├── .env                          # Variables de entorno
└── README.md                     # Documentación básica
```

## 🚀 Instalación y Configuración

### Prerrequisitos

- Docker y Docker Compose
- Credenciales AWS con acceso a Bedrock
- Python 3.11+ (para desarrollo local)

### 1. Configuración de Variables de Entorno

```bash
# Copiar archivo de ejemplo
Copy-Item env.example .env

# Editar .env con tus credenciales
notepad .env
```

**Variables requeridas:**
```env
# AWS Bedrock Configuration
BEDROCK_MODEL_ID=anthropic.claude-3-haiku-20240307-v1:0
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=tu_access_key_aqui
AWS_SECRET_ACCESS_KEY=tu_secret_key_aqui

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

### 2. Inicio del Sistema

**Opción A: Script Automático (Recomendado)**
```powershell
.\scripts\start.ps1
```

**Opción B: Manual**
```powershell
# Iniciar servicios
docker-compose up -d

# Verificar estado
docker-compose ps

# Ver logs
docker-compose logs -f
```

## 🔧 Componentes del Sistema

### 1. API FastAPI (Puerto 8000)

**Endpoints disponibles:**

#### Generación de Datos
- **POST** `/generate` - Genera casos sintéticos
- **GET** `/opciones` - Lista tipos de caso disponibles

#### Sistema RAG
- **GET** `/rag/stats` - Estadísticas de la BD vectorial
- **POST** `/rag/search` - Búsqueda en documentos médicos

#### Documentación
- **GET** `/docs` - Documentación Swagger interactiva

### 2. ChromaDB (Puerto 8001)

Base de datos vectorial para almacenar y buscar documentos médicos:
- Guías clínicas (PDFs)
- Manuales médicos (PDFs)
- Templates de casos (JSON)

### 3. Sistema RAG

**Funcionalidades:**
- Extracción de texto de PDFs
- Generación de embeddings con sentence-transformers
- Búsqueda semántica en documentos
- Integración automática en prompts

## 📊 Tipos de Casos Soportados

### 1. Cáncer de Próstata
- **Archivo**: `prompt-solicitud-prostata-aws.txt`
- **Campos**: 107 variables clínicas
- **Validaciones**: Solo pacientes masculinos
- **Ejemplo**: `sintetico_prostata_1.jsonl`

### 2. Cáncer de Mama
- **Archivo**: `prompt-solicitud-mama-aws.txt`
- **Campos**: 170 variables clínicas
- **Validaciones**: Coherencia clínica
- **Ejemplo**: `sintetico_mama_1.jsonl`

## 🎮 Uso del Sistema

### 1. Generación via API

**Generar caso de próstata:**
```powershell
$body = @{
    eleccion = "prostata"
    n = 1
    temperature = 0.7
    pretty = $true
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/generate" -Method POST -Body $body -ContentType "application/json"
```

**Generar caso de mama:**
```powershell
$body = @{
    eleccion = "mama"
    n = 2
    temperature = 0.8
    use_rag = $true
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/generate" -Method POST -Body $body -ContentType "application/json"
```

### 2. Generación via CLI

```powershell
# Generar caso de próstata
python -m src.cli generar --eleccion prostata --n 1 --temperature 0.7 --pretty

# Generar caso de mama con RAG
python -m src.cli generar --eleccion mama --n 2 --temperature 0.8 --use-rag

# Generar con perfil de variabilidad
python -m src.cli generar --eleccion prostata --perfil perfil_localizado.json
```

### 3. Parámetros de Generación

| Parámetro | Descripción | Rango | Default |
|-----------|-------------|-------|---------|
| `temperature` | Controla aleatoriedad | 0.0-1.0 | 0.2 |
| `top_p` | Nucleus sampling | 0.0-1.0 | 1.0 |
| `top_k` | Top-k sampling | 1-100 | 0 |
| `n` | Número de casos | 1-100 | 1 |
| `pretty` | Formato legible | true/false | false |
| `use_rag` | Usar sistema RAG | true/false | true |
| `validate_clinical` | Validación clínica | true/false | true |

## 📚 Gestión de Conocimiento Médico

### Agregar PDFs Médicos

1. **Colocar archivos** en las carpetas correspondientes:
   ```
   knowledge/
   ├── guidelines/     # Guías clínicas
   └── manuals/        # Manuales médicos
   ```

2. **Reiniciar sistema** para procesar:
   ```powershell
   docker-compose restart api
   ```

3. **Verificar procesamiento**:
   ```powershell
   Invoke-WebRequest -Uri "http://localhost:8000/rag/stats"
   ```

### Tipos de Documentos Soportados

- **PDFs**: Guías clínicas, manuales médicos
- **JSON**: Templates de casos clínicos
- **Procesamiento**: Extracción automática de texto y generación de embeddings

## 🔍 Validación y Calidad

### Validaciones Implementadas

1. **Coherencia Demográfica**:
   - Cáncer de próstata solo en hombres
   - Edades realistas (40-95 años)
   - RUTs chilenos dummy

2. **Coherencia Clínica**:
   - Gleason Score 6-10
   - PSA positivo
   - Staging TNM consistente
   - Tratamientos apropiados por estadio

3. **Validación de Formularios**:
   - Campos requeridos presentes
   - Dependencias lógicas respetadas
   - Formatos de fecha correctos

### Metadatos de Validación

Cada caso incluye:
```json
{
  "__validation__": {
    "is_valid": true,
    "errors": [],
    "warnings": []
  }
}
```

## 📈 Monitoreo y Estadísticas

### Estadísticas de Generación

```powershell
# Ver estadísticas RAG
Invoke-WebRequest -Uri "http://localhost:8000/rag/stats"

# Ver opciones disponibles
Invoke-WebRequest -Uri "http://localhost:8000/opciones"
```

### Logs del Sistema

```powershell
# Ver logs de la API
docker-compose logs api

# Ver logs de ChromaDB
docker-compose logs chromadb

# Ver todos los logs
docker-compose logs -f
```

## 🛠️ Desarrollo y Personalización

### Agregar Nuevo Tipo de Caso

1. **Crear prompt** en `prompts/`:
   ```
   prompt-solicitud-nuevo-tipo-aws.txt
   ```

2. **Actualizar mapping**:
   ```json
   {
     "prostata": "prompt-solicitud-prostata-aws.txt",
     "mama": "prompt-solicitud-mama-aws.txt",
     "nuevo_tipo": "prompt-solicitud-nuevo-tipo-aws.txt"
   }
   ```

3. **Reiniciar sistema**:
   ```powershell
   docker-compose restart api
   ```

### Personalizar Validaciones

Editar `src/clinical_validators.py` para agregar reglas específicas.

### Modificar Parámetros de RAG

Configurar en `src/rag_system.py`:
- Modelo de embeddings
- Tamaño de chunks
- Estrategia de búsqueda

## 🔧 Solución de Problemas

### Problemas Comunes

1. **Error de credenciales AWS**:
   ```
   UnrecognizedClientException: The security token included in the request is invalid
   ```
   - Verificar credenciales en `.env`
   - Reiniciar contenedores

2. **ChromaDB no responde**:
   ```powershell
   docker-compose restart chromadb
   ```

3. **Archivos no se generan**:
   - Verificar permisos en carpeta `outputs/`
   - Revisar logs: `docker-compose logs api`

### Comandos de Diagnóstico

```powershell
# Estado de contenedores
docker-compose ps

# Verificar conectividad
Invoke-WebRequest -Uri "http://localhost:8000/opciones"

# Reiniciar todo
docker-compose down && docker-compose up -d
```

## 📋 Especificaciones Técnicas

### Dependencias Principales

- **FastAPI**: API REST
- **boto3**: Cliente AWS Bedrock
- **sentence-transformers**: Embeddings
- **ChromaDB**: Base de datos vectorial
- **PyPDF2**: Extracción de texto
- **uvicorn**: Servidor ASGI

### Recursos del Sistema

- **RAM mínima**: 4GB
- **CPU**: 2 cores
- **Almacenamiento**: 10GB (incluyendo modelos)
- **Red**: Puerto 8000 (API), 8001 (ChromaDB)

### Límites de Rendimiento

- **Generación**: ~2-5 segundos por caso
- **Concurrente**: Hasta 10 requests simultáneos
- **Almacenamiento**: ~1MB por caso generado
- **RAG**: ~100ms por búsqueda

## 📞 Soporte

Para problemas o preguntas:
1. Revisar logs del sistema
2. Verificar configuración de variables
3. Consultar documentación de endpoints en `/docs`

---

**Versión**: 1.0.0  
**Última actualización**: Octubre 2025  
**Compatibilidad**: Docker, Windows PowerShell, AWS Bedrock
