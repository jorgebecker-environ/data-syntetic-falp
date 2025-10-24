from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from .generator import generate_records

try:
    from dotenv import load_dotenv
    import os
    load_dotenv()  # carga variables desde .env si existe
except Exception:
    import os
    # si no está dotenv, seguimos con entorno limpio


def _compute_auto_output_path(choice: str, out_dir: Path) -> Path:
    target_dir = out_dir / choice
    target_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"sintetico_{choice}_"
    existing = sorted(target_dir.glob(f"{prefix}*.jsonl"))
    next_index = 1
    if existing:
        for p in existing:
            name = p.stem
            if name.startswith(prefix):
                suffix = name[len(prefix):]
                if suffix.isdigit():
                    next_index = max(next_index, int(suffix) + 1)
    return target_dir / f"{prefix}{next_index}.jsonl"


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Generador de datos sintéticos con AWS Bedrock")

    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generar", help="Generar datos sintéticos")
    gen.add_argument("--eleccion", required=True, help="Clave definida en prompts/mapping.json")
    gen.add_argument("--n", type=int, default=int(os.getenv("GEN_N", "1")), help="Número de registros a generar")
    gen.add_argument("--out", required=False, default=None, help="Ruta de salida JSONL (opcional)")
    gen.add_argument("--out-dir", required=False, default=os.getenv("OUT_DIR", "outputs"), help="Directorio base para salidas auto-nombradas")
    gen.add_argument("--pretty", action="store_true", help="Imprimir con indentación si n=1 (no JSONL)")
    gen.add_argument("--model", required=False, default=os.getenv("BEDROCK_MODEL_ID"), help="Model ID de Bedrock")
    gen.add_argument("--region", default=os.getenv("AWS_REGION"), help="Región AWS (opcional)")
    gen.add_argument("--temperature", type=float, default=float(os.getenv("GEN_TEMPERATURE", "0.2")), help="Temperatura (0.0-1.0)")
    gen.add_argument("--top-p", type=float, default=None, help="Top-p (0.0-1.0)")
    gen.add_argument("--top-k", type=int, default=None, help="Top-k (entero > 0)")
    gen.add_argument("--system", default=os.getenv("GEN_SYSTEM"), help="Mensaje de sistema opcional")
    gen.add_argument("--perfil", default=None, help="Ruta a JSON con perfil de variabilidad controlada")
    gen.add_argument("--prompts-dir", default=os.getenv("PROMPTS_DIR", "prompts"), help="Directorio de prompts")
    gen.add_argument("--no-rag", action="store_true", help="Deshabilitar sistema RAG")
    gen.add_argument("--no-validate", action="store_true", help="Deshabilitar validación clínica")

    args = parser.parse_args(argv)

    if args.command == "generar":
        if not args.model:
            raise SystemExit("--model es requerido (o definir BEDROCK_MODEL_ID en .env)")
        prompts_dir = Path(args.prompts_dir)

        if args.out:
            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            out_path = _compute_auto_output_path(args.eleccion, Path(args.out_dir))

        generate_records(
            choice=args.eleccion,
            n=args.n,
            model_id=args.model,
            prompts_dir=prompts_dir,
            output_path=out_path,
            region_name=args.region,
            temperature=args.temperature,
            system_message=args.system,
            pretty=args.pretty,
            top_p=args.__dict__.get("top_p"),
            top_k=args.__dict__.get("top_k"),
            perfil_path=Path(args.perfil) if args.perfil else None,
            use_rag=not args.no_rag,
            validate_clinical=not args.no_validate,
        )


if __name__ == "__main__":
    main()
