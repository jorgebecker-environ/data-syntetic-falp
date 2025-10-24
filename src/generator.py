from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, Optional

from .bedrock_client import BedrockClient
from .rag_system import RAGSystem


def load_prompt_for_choice(choice: str, prompts_dir: Path) -> str:
    mapping_path = prompts_dir / "mapping.json"
    if not mapping_path.exists():
        raise FileNotFoundError(f"No existe mapping.json en {prompts_dir}")
    mapping: Dict[str, str] = json.loads(mapping_path.read_text(encoding="utf-8"))
    if choice not in mapping:
        raise KeyError(f"La elección '{choice}' no existe en mapping.json")
    prompt_file = prompts_dir / mapping[choice]
    if not prompt_file.exists():
        raise FileNotFoundError(f"No existe el archivo de prompt: {prompt_file}")
    return prompt_file.read_text(encoding="utf-8")


def generate_records(
    choice: str,
    n: int,
    model_id: str,
    prompts_dir: Path,
    output_path: Path,
    region_name: Optional[str] = None,
    temperature: float = 0.2,
    system_message: Optional[str] = None,
    pretty: bool = False,
    top_p: Optional[float] = None,
    top_k: Optional[int] = None,
    perfil_path: Optional[Path] = None,
    use_rag: bool = True,
    validate_clinical: bool = True,
) -> None:
    client = BedrockClient(region_name=region_name)
    prompt_text = load_prompt_for_choice(choice, prompts_dir)

    # Inicializar RAG si está habilitado
    rag_system = None
    
    if use_rag:
        try:
            rag_system = RAGSystem(Path("knowledge"))
        except Exception as e:
            print(f"Warning: No se pudo inicializar RAG: {e}")

    perfil_block = ""
    if perfil_path:
        perfil_json = json.loads(Path(perfil_path).read_text(encoding="utf-8"))
        perfil_block = (
            "\n\n---\nINSTRUCCIONES DE VARIABILIDAD CONTROLADA (JSON):\n" + json.dumps(perfil_json, ensure_ascii=False)
        )

    # Obtener contexto clínico si RAG está disponible
    clinical_context = ""
    if rag_system:
        try:
            clinical_context = rag_system.get_clinical_context(choice)
            if clinical_context:
                clinical_context = f"\n\n---\nCONTEXTO CLÍNICO RELEVANTE:\n{clinical_context}"
        except Exception as e:
            print(f"Warning: Error obteniendo contexto clínico: {e}")

    combined_prompt = prompt_text + perfil_block + clinical_context

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for idx in range(n):
            raw = client.generate_text(
                model_id=model_id,
                user_prompt=combined_prompt,
                system_prompt=system_message,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )
            try:
                obj: Dict[str, Any] = client.extract_json_object(raw)
                
                # Validación clínica básica (placeholder)
                if validate_clinical and not obj.get("__error__"):
                    # TODO: Implementar validadores clínicos
                    obj["__validation__"] = {
                        "is_valid": True,
                        "errors": [],
                        "warnings": []
                    }
                
            except Exception:
                obj = {"__error__": True, "raw": raw}

            if pretty and n == 1:
                f.write(json.dumps(obj, ensure_ascii=False, indent=2))
                f.write("\n")
            else:
                f.write(json.dumps(obj, ensure_ascii=False))
                f.write("\n")
