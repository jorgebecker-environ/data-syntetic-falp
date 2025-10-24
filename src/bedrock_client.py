from __future__ import annotations

import json
import re
from typing import Optional, Dict, Any

import boto3


class BedrockClient:
    def __init__(self, region_name: Optional[str] = None) -> None:
        self.client = boto3.client("bedrock-runtime", region_name=region_name) if region_name else boto3.client("bedrock-runtime")

    def generate_text(
        self,
        model_id: str,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        top_p: Optional[float] = None,
        top_k: Optional[int] = None,
    ) -> str:
        """Genera texto con Bedrock usando converse si está disponible y hace fallback a invoke_model.
        Devuelve el texto bruto del modelo.
        """
        # Intento 1: converse API (modelos con chat nativo)
        try:
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"text": user_prompt},
                    ],
                }
            ]
            system = [{"text": system_prompt}] if system_prompt else None
            inference_cfg: Dict[str, Any] = {
                "temperature": temperature,
                "maxTokens": max_tokens,
            }
            if top_p is not None:
                inference_cfg["topP"] = top_p
            if top_k is not None:
                inference_cfg["topK"] = top_k

            response = self.client.converse(
                modelId=model_id,
                messages=messages,
                inferenceConfig=inference_cfg,
                system=system,  # type: ignore[arg-type]
            )
            parts = response.get("output", {}).get("message", {}).get("content", [])
            if parts and isinstance(parts, list) and "text" in parts[0]:
                return parts[0]["text"]
        except Exception:
            pass

        # Intento 2: invoke_model (Anthropic)
        # Algunos modelos no soportan top_k; probamos con y sin.
        def _invoke(allow_top_k: bool) -> Optional[str]:
            body: Dict[str, Any] = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": user_prompt},
                        ],
                    }
                ],
            }
            if system_prompt:
                body["system"] = system_prompt
            if top_p is not None:
                body["top_p"] = top_p
            if allow_top_k and top_k is not None:
                body["top_k"] = top_k

            result = self.client.invoke_model(
                modelId=model_id,
                contentType="application/json",
                accept="application/json",
                body=json.dumps(body),
            )
            payload = result.get("body")
            text: Optional[str] = None
            if hasattr(payload, "read"):
                data = json.loads(payload.read())
                content = data.get("content")
                if isinstance(content, list) and content and "text" in content[0]:
                    text = content[0]["text"]
            else:
                data = json.loads(payload) if isinstance(payload, str) else {}
                content = data.get("content")
                if isinstance(content, list) and content and "text" in content[0]:
                    text = content[0]["text"]
            return text

        try:
            text = _invoke(allow_top_k=True)
            if text:
                return text
        except Exception:
            # Reintenta sin top_k por si el proveedor no lo soporta
            try:
                text = _invoke(allow_top_k=False)
                if text:
                    return text
            except Exception as ex:
                raise RuntimeError(f"Error llamando Bedrock (invoke_model): {ex}")

        raise RuntimeError("No se pudo obtener texto desde Bedrock.")

    @staticmethod
    def extract_json_object(raw_text: str) -> Dict[str, Any]:
        """Extrae el primer objeto JSON bien balanceado del texto. Si el texto ya es JSON, lo parsea directo."""
        raw_text = raw_text.strip()
        try:
            return json.loads(raw_text)
        except Exception:
            pass
        start = raw_text.find("{")
        if start == -1:
            raise ValueError("No se encontró objeto JSON en la respuesta del modelo.")
        depth = 0
        for idx in range(start, len(raw_text)):
            ch = raw_text[idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    candidate = raw_text[start : idx + 1]
                    try:
                        return json.loads(candidate)
                    except Exception:
                        continue
        raise ValueError("No se pudo parsear un objeto JSON válido.")
