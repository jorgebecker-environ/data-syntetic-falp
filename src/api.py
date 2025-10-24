from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Literal
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .cli import _compute_auto_output_path  # reutilizamos lógica de auto-nombrado
from .generator import generate_records

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

app = FastAPI(
    title="Sistema de Datos Sintéticos Médicos",
    description="Sistema diferenciado para Doctores y Pacientes",
    version="2.0.0"
)

# Enum para tipos de usuario
class UserType(str, Enum):
    DOCTOR = "doctor"
    PATIENT = "patient"

# Dependencia para verificar tipo de usuario
def get_user_type(x_user_type: str = Header(None)) -> UserType:
    if x_user_type not in ["doctor", "patient"]:
        raise HTTPException(status_code=400, detail="Header 'X-User-Type' debe ser 'doctor' o 'patient'")
    return UserType(x_user_type)


class GenerateRequest(BaseModel):
    eleccion: str = Field(..., description="Clave definida en prompts/mapping.json")
    n: int = Field(1, ge=1, description="Número de registros a generar")
    model: Optional[str] = Field(default=os.getenv("BEDROCK_MODEL_ID"))
    region: Optional[str] = Field(default=os.getenv("AWS_REGION"))
    temperature: float = Field(default=float(os.getenv("GEN_TEMPERATURE", "0.2")), ge=0.0, le=1.0)
    top_p: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    top_k: Optional[int] = Field(default=None, ge=1)
    pretty: bool = Field(default=False)
    system: Optional[str] = Field(default=os.getenv("GEN_SYSTEM"))
    prompts_dir: str = Field(default=os.getenv("PROMPTS_DIR", "prompts"))
    out_dir: str = Field(default=os.getenv("OUT_DIR", "outputs"))
    perfil: Optional[str] = Field(default=None, description="Ruta a JSON de perfil")
    use_rag: bool = Field(default=True, description="Usar sistema RAG")
    validate_clinical: bool = Field(default=True, description="Validar coherencia clínica")

class PatientQuery(BaseModel):
    query: str = Field(..., description="Consulta del paciente")
    specialty: Optional[str] = Field(None, description="Especialidad médica")
    urgency: Literal["low", "medium", "high"] = Field("medium", description="Nivel de urgencia")

class DoctorAnalysis(BaseModel):
    case_id: str = Field(..., description="ID del caso")
    diagnosis: str = Field(..., description="Diagnóstico")
    treatment_plan: str = Field(..., description="Plan de tratamiento")
    follow_up: str = Field(..., description="Seguimiento recomendado")
    notes: Optional[str] = Field(None, description="Notas adicionales")

class PatientInfo(BaseModel):
    patient_id: str = Field(..., description="ID del paciente")
    age: int = Field(..., ge=0, le=120, description="Edad del paciente")
    gender: Literal["male", "female", "other"] = Field(..., description="Género")
    medical_history: Optional[str] = Field(None, description="Historial médico")
    current_symptoms: str = Field(..., description="Síntomas actuales")
    duration: str = Field(..., description="Duración de los síntomas")


# ==================== RUTAS GENERALES ====================

@app.get("/")
def root():
    """Página principal con información del sistema"""
    return {
        "message": "Sistema de Datos Sintéticos Médicos",
        "version": "2.0.0",
        "endpoints": {
            "doctor": "/doctor/*",
            "patient": "/patient/*",
            "docs": "/docs"
        }
    }

@app.get("/opciones")
def options(prompts_dir: str = os.getenv("PROMPTS_DIR", "prompts")):
    mapping_path = Path(prompts_dir) / "mapping.json"
    if not mapping_path.exists():
        raise HTTPException(status_code=500, detail=f"No existe {mapping_path}")
    try:
        import json
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
        keys = sorted(list(mapping.keys()))
        return {"elecciones": keys, "mapping": mapping}
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error leyendo mapping.json: {ex}")

# ==================== RUTAS PARA DOCTORES ====================

@app.get("/doctor/dashboard")
def doctor_dashboard(user_type: UserType = Depends(get_user_type)):
    """Dashboard principal para doctores"""
    if user_type != UserType.DOCTOR:
        raise HTTPException(status_code=403, detail="Acceso denegado: Solo para doctores")
    
    return {
        "user_type": "doctor",
        "dashboard": {
            "title": "Panel de Control Médico",
            "features": [
                "Generación de casos clínicos",
                "Análisis de datos sintéticos",
                "Búsqueda en base de conocimiento",
                "Estadísticas de casos",
                "Herramientas de diagnóstico"
            ],
            "quick_actions": [
                {"action": "generate_cases", "description": "Generar casos clínicos"},
                {"action": "search_knowledge", "description": "Buscar en conocimiento médico"},
                {"action": "view_stats", "description": "Ver estadísticas"},
                {"action": "analyze_patient", "description": "Analizar caso de paciente"}
            ]
        }
    }

@app.get("/doctor/options")
def doctor_options(user_type: UserType = Depends(get_user_type)):
    """Opciones de generación disponibles para doctores"""
    if user_type != UserType.DOCTOR:
        raise HTTPException(status_code=403, detail="Acceso denegado: Solo para doctores")
    
    return {
        "user_type": "doctor",
        "available_cases": [
            {"id": "mama", "name": "Cáncer de Mama", "description": "Casos de oncología mamaria"},
            {"id": "prostata", "name": "Cáncer de Próstata", "description": "Casos de urología oncológica"},
            {"id": "informe_completo_paciente", "name": "Informe Completo", "description": "Informe médico completo"}
        ],
        "analysis_tools": [
            {"tool": "differential_diagnosis", "name": "Diagnóstico Diferencial"},
            {"tool": "treatment_planning", "name": "Planificación de Tratamiento"},
            {"tool": "prognosis_assessment", "name": "Evaluación de Pronóstico"}
        ]
    }

@app.post("/doctor/generate")
def doctor_generate(payload: GenerateRequest, user_type: UserType = Depends(get_user_type)):
    """Generar datos sintéticos para análisis médico (solo doctores)"""
    if user_type != UserType.DOCTOR:
        raise HTTPException(status_code=403, detail="Acceso denegado: Solo para doctores")
    
    if not payload.model:
        raise HTTPException(status_code=400, detail="model es requerido (o define BEDROCK_MODEL_ID)")

    prompts_dir = Path(payload.prompts_dir)
    out_path = _compute_auto_output_path(payload.eleccion, Path(payload.out_dir))

    try:
        generate_records(
            choice=payload.eleccion,
            n=payload.n,
            model_id=payload.model,
            prompts_dir=prompts_dir,
            output_path=out_path,
            region_name=payload.region,
            temperature=payload.temperature,
            system_message=payload.system,
            pretty=payload.pretty,
            top_p=payload.top_p,
            top_k=payload.top_k,
            perfil_path=Path(payload.perfil) if payload.perfil else None,
            use_rag=payload.use_rag,
            validate_clinical=payload.validate_clinical,
        )
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error generando datos: {ex}")

    if not out_path.exists():
        raise HTTPException(status_code=500, detail="Archivo de salida no encontrado")

    return FileResponse(path=str(out_path), filename=out_path.name, media_type="application/jsonl")

@app.post("/doctor/analyze")
def doctor_analyze(analysis: DoctorAnalysis, user_type: UserType = Depends(get_user_type)):
    """Analizar caso clínico (solo doctores)"""
    if user_type != UserType.DOCTOR:
        raise HTTPException(status_code=403, detail="Acceso denegado: Solo para doctores")
    
    # Simular análisis médico
    return {
        "user_type": "doctor",
        "case_id": analysis.case_id,
        "analysis": {
            "diagnosis": analysis.diagnosis,
            "treatment_plan": analysis.treatment_plan,
            "follow_up": analysis.follow_up,
            "notes": analysis.notes,
            "confidence_score": 0.85,
            "recommendations": [
                "Seguimiento en 2 semanas",
                "Continuar con tratamiento actual",
                "Monitorear efectos secundarios"
            ]
        },
        "timestamp": "2025-10-22T18:00:00Z"
    }


@app.get("/rag/stats")
def rag_stats():
    """Obtiene estadísticas de la base de datos vectorial."""
    try:
        from .rag_system import RAGSystem
        rag_system = RAGSystem(Path("knowledge"))
        stats = rag_system.get_database_stats()
        return stats
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error obteniendo estadísticas RAG: {ex}")


@app.post("/rag/search")
def rag_search(query: str, top_k: int = 5, specialty: str = None):
    """Busca en la base de datos vectorial."""
    try:
        from .rag_system import RAGSystem
        rag_system = RAGSystem(Path("knowledge"))
        results = rag_system.search_relevant_context(query, top_k, specialty)
        return {"query": query, "results": results}
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error en búsqueda RAG: {ex}")


@app.post("/generate")
def generate(payload: GenerateRequest):
    if not payload.model:
        raise HTTPException(status_code=400, detail="model es requerido (o define BEDROCK_MODEL_ID)")

    prompts_dir = Path(payload.prompts_dir)
    out_path = _compute_auto_output_path(payload.eleccion, Path(payload.out_dir))

    try:
        generate_records(
            choice=payload.eleccion,
            n=payload.n,
            model_id=payload.model,
            prompts_dir=prompts_dir,
            output_path=out_path,
            region_name=payload.region,
            temperature=payload.temperature,
            system_message=payload.system,
            pretty=payload.pretty,
            top_p=payload.top_p,
            top_k=payload.top_k,
            perfil_path=Path(payload.perfil) if payload.perfil else None,
            use_rag=payload.use_rag,
            validate_clinical=payload.validate_clinical,
        )
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error generando datos: {ex}")

    if not out_path.exists():
        raise HTTPException(status_code=500, detail="Archivo de salida no encontrado")

    return FileResponse(path=str(out_path), filename=out_path.name, media_type="application/jsonl")
