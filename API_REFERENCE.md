# 🔌 Referencia de API - Sistema de Datos Sintéticos Médicos

## Base URL
```
http://localhost:8000
```

## Autenticación
No requiere autenticación (desarrollo local).

---

## 📊 Endpoints de Generación

### POST /generate
Genera casos médicos sintéticos.

**Request Body:**
```json
{
  "eleccion": "prostata",
  "n": 1,
  "temperature": 0.7,
  "top_p": 1.0,
  "top_k": 0,
  "pretty": true,
  "use_rag": true,
  "validate_clinical": true,
  "model": "anthropic.claude-3-haiku-20240307-v1:0",
  "region": "us-east-1",
  "system": "Eres un experto médico...",
  "prompts_dir": "prompts",
  "out_dir": "outputs",
  "perfil": "path/to/profile.json"
}
```

**Parámetros:**

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `eleccion` | string | ✅ | Tipo de caso: "prostata", "mama" |
| `n` | integer | ❌ | Número de casos a generar (1-100) |
| `temperature` | float | ❌ | Aleatoriedad (0.0-1.0) |
| `top_p` | float | ❌ | Nucleus sampling (0.0-1.0) |
| `top_k` | integer | ❌ | Top-k sampling (1-100) |
| `pretty` | boolean | ❌ | Formato legible (solo n=1) |
| `use_rag` | boolean | ❌ | Usar sistema RAG |
| `validate_clinical` | boolean | ❌ | Validación clínica |
| `model` | string | ❌ | Modelo de Bedrock |
| `region` | string | ❌ | Región AWS |
| `system` | string | ❌ | Mensaje de sistema |
| `prompts_dir` | string | ❌ | Directorio de prompts |
| `out_dir` | string | ❌ | Directorio de salida |
| `perfil` | string | ❌ | Archivo de perfil JSON |

**Response:**
- **200 OK**: Archivo JSONL generado
- **400 Bad Request**: Parámetros inválidos
- **500 Internal Server Error**: Error de generación

**Headers de respuesta:**
```
Content-Type: application/jsonl
Content-Disposition: attachment; filename="sintetico_prostata_1.jsonl"
```

**Ejemplo de uso:**
```powershell
$body = @{
    eleccion = "prostata"
    n = 1
    temperature = 0.7
    pretty = $true
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/generate" -Method POST -Body $body -ContentType "application/json"
```

---

## 📋 Endpoints de Información

### GET /opciones
Obtiene los tipos de caso disponibles.

**Response:**
```json
{
  "elecciones": ["prostata", "mama", "informe_completo_paciente"],
  "mapping": {
    "prostata": "prompt-solicitud-prostata-aws.txt",
    "mama": "prompt-solicitud-mama-aws.txt",
    "informe_completo_paciente": "prompt-informe-completo-aws.txt"
  }
}
```

**Ejemplo de uso:**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/opciones"
```

---

## 🧠 Endpoints del Sistema RAG

### GET /rag/stats
Obtiene estadísticas de la base de datos vectorial.

**Response:**
```json
{
  "total_documents": 150,
  "by_type": {
    "guideline": 45,
    "manual": 30,
    "template": 75
  },
  "collection_name": "medical_documents",
  "chroma_host": "chromadb"
}
```

**Ejemplo de uso:**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/rag/stats"
```

### POST /rag/search
Busca documentos relevantes en la base de conocimiento.

**Request Body:**
```json
{
  "query": "cáncer de próstata Gleason 8 tratamiento",
  "top_k": 5,
  "specialty": "urologia"
}
```

**Parámetros:**

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `query` | string | ✅ | Consulta de búsqueda |
| `top_k` | integer | ❌ | Número de resultados (default: 5) |
| `specialty` | string | ❌ | Especialidad médica |

**Response:**
```json
{
  "query": "cáncer de próstata Gleason 8 tratamiento",
  "results": [
    {
      "text": "Para pacientes con Gleason 8...",
      "metadata": {
        "source": "knowledge/guidelines/guia_prostata.pdf",
        "type": "guideline",
        "filename": "guia_prostata.pdf",
        "specialty": "urologia"
      },
      "similarity": 0.85,
      "id": "guia_prostata_chunk_12"
    }
  ]
}
```

**Ejemplo de uso:**
```powershell
$body = @{
    query = "cáncer de próstata Gleason 8"
    top_k = 3
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/rag/search" -Method POST -Body $body -ContentType "application/json"
```

---

## 📚 Documentación Interactiva

### GET /docs
Documentación Swagger interactiva.

**URL:** http://localhost:8000/docs

Permite probar todos los endpoints directamente desde el navegador.

---

## 📝 Ejemplos de Casos Generados

### Caso de Cáncer de Próstata
```json
{
  "record_id": 1234567,
  "formulario_de_testeo": "Sí",
  "tipo_comite": "Comité Urología",
  "rut": "12.345.678-K",
  "nombre": "Carlos González Pérez",
  "fecha_nac": "15-03-1960",
  "edad": 63,
  "prevision": "Fonasa",
  "convenio_prevision": "",
  "convenio_falp": "Sí",
  "nficha": "12.345.678-K",
  "virgen_tto": "No",
  "cie10": "C61X",
  "caprostata_tipo": "Localmente Avanzado",
  "caprostata_metastasico": null,
  "caprostata_riesgo": "Alto riesgo",
  "ecog": 1,
  "comorbilidades": "Sí",
  "enfermedad_cardiovascular": "Sí",
  "hipertension": "Sí",
  "enfermedad_cerebrovascular": "No",
  "diabetes": "No",
  "apa_fecha": "10-06-2023",
  "apa_totalcores": 12,
  "apa_positivecores": 8,
  "apa_compromisocores": 67,
  "apa_gleason": 4,
  "apa_gleason1": 4,
  "apa_gleasonscore": 8,
  "fecha_examen_ape": "05-06-2023",
  "ape": 15.2,
  "fecha_informe_imagenes": "12-06-2023",
  "imag_compextracapsular": "Sí",
  "vvss": "Sí",
  "pirads": 4,
  "imag_metastasis": "Sin metástasis a distancia",
  "imag_numlesiones": 0,
  "m_clin": "M0",
  "t_clin": "T3a",
  "n_clin": "N0",
  "biopsia": "Sí",
  "biop_gleason": 4,
  "biop_gleason1": 4,
  "biop_scoregleason": 8,
  "biop_compperineural": "Sí",
  "biop_complinfovascular": "No",
  "biop_compextracaps": "Sí",
  "biop_compvesiculassem": "No",
  "biop_compganglios": "No",
  "m_apa": "M0",
  "t_apa": "T3a",
  "n_apa": "N0",
  "tto_intencion": "Curativo",
  "tto_qx": "Sí",
  "tto_tipoqx": ["Prostatectomía robótica"],
  "detalle_otra_cirugia": null,
  "tto_rt": "Sí",
  "seleccion_radioterapia": "Adyuvante",
  "t_cnica_radioterapia": "Compleja",
  "ape_al_salvataje": null,
  "tto_qt": "No",
  "tto_tipoqt": [],
  "detalle_otra_quimioterapia": null,
  "tto_qtduracion": "",
  "tto_hormono": "Sí",
  "tto_tipohormono": ["BICALUTAMIDA"],
  "detalle_otra_hormonoterapia": null,
  "tto_hormonoduracion": "24 meses",
  "tto_estudio": "No",
  "tto_otro": "No",
  "tto_otroesp": null,
  "resumen_de_caso": "Paciente de 63 años, ECOG 1, con cáncer de próstata localmente avanzado de alto riesgo (Gleason 8, PSA 15.2 ng/ml). Plan terapéutico: prostatectomía robótica seguida de radioterapia adyuvante y hormonoterapia con bicalutamida por 24 meses.",
  "solicitud_de_comit_complete": "Complete",
  "pdf_comite": null,
  "extras_complete": "Complete",
  "__validation__": {
    "is_valid": true,
    "errors": [],
    "warnings": []
  }
}
```

### Caso de Cáncer de Mama
```json
{
  "record_id": 2345678,
  "formulario_de_testeo": "Sí",
  "tipo_comite": "Comité Oncología Mama",
  "rut": "23.456.789-1",
  "nombre": "María Rodríguez Silva",
  "fecha_nac": "22-08-1975",
  "edad": 48,
  "prevision": "Isapre",
  "convenio_prevision": "Colmena",
  "convenio_falp": "Sí",
  "nficha": "23.456.789-1",
  "virgen_tto": "No",
  "cie10": "C50.9",
  "tipo_tumor_mama": "Invasivo",
  "subtipo_molecular": "Luminal B",
  "er_status": "Positivo",
  "pr_status": "Positivo",
  "her2_status": "Negativo",
  "ki67": 25,
  "tumor_size_mm": 25,
  "t_stage": "T2",
  "n_stage": "N1",
  "m_stage": "M0",
  "grado_histologico": "Grado 2",
  "ecog": 0,
  "comorbilidades": "No",
  "enfermedad_cardiovascular": "No",
  "hipertension": "No",
  "diabetes": "No",
  "fecha_diagnostico": "15-09-2023",
  "fecha_cirugia": "25-09-2023",
  "tipo_cirugia": "Mastectomía",
  "reconstruccion": "Sí",
  "tipo_reconstruccion": "Implante",
  "tto_quimioterapia": "Sí",
  "regimen_quimioterapia": ["AC-T"],
  "num_ciclos": 8,
  "tto_radioterapia": "Sí",
  "tipo_radioterapia": "Adyuvante",
  "tto_hormonal": "Sí",
  "tipo_hormonal": ["Tamoxifeno"],
  "duracion_hormonal": "5 años",
  "tto_targeted": "No",
  "tipo_targeted": [],
  "resumen_de_caso": "Paciente de 48 años, ECOG 0, con cáncer de mama invasivo Luminal B (ER+, PR+, HER2-, Ki67 25%), T2N1M0. Tratamiento: mastectomía con reconstrucción, quimioterapia AC-T, radioterapia adyuvante y hormonoterapia con tamoxifeno por 5 años.",
  "solicitud_de_comit_complete": "Complete",
  "pdf_comite": null,
  "extras_complete": "Complete",
  "__validation__": {
    "is_valid": true,
    "errors": [],
    "warnings": []
  }
}
```

---

## ⚠️ Códigos de Error

| Código | Descripción | Solución |
|--------|-------------|----------|
| 400 | Bad Request | Verificar parámetros de entrada |
| 404 | Not Found | Endpoint no existe |
| 500 | Internal Server Error | Error del servidor, revisar logs |
| 503 | Service Unavailable | Servicio no disponible |

---

## 🔧 Configuración Avanzada

### Variables de Entorno

```env
# AWS Configuration
BEDROCK_MODEL_ID=anthropic.claude-3-haiku-20240307-v1:0
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=tu_access_key
AWS_SECRET_ACCESS_KEY=tu_secret_key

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

### Límites de Rate

- **Generación**: 10 requests/minuto
- **Búsqueda RAG**: 100 requests/minuto
- **Tamaño de archivo**: 10MB máximo

---

## 📞 Soporte

Para problemas técnicos:
1. Revisar logs: `docker-compose logs api`
2. Verificar estado: `docker-compose ps`
3. Consultar documentación: http://localhost:8000/docs
