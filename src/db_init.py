#!/usr/bin/env python3
"""
Script para inicializar la base de datos vectorial con documentos médicos.
Útil para Docker y despliegues en producción.
"""

import sys
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent))

from rag_system import RAGSystem


def main():
    """Inicializa la base de datos vectorial."""
    print("=== Inicializador de Base de Datos Vectorial ===")
    
    # Directorio de conocimiento
    knowledge_dir = Path("knowledge")
    
    if not knowledge_dir.exists():
        print(f"Error: Directorio {knowledge_dir} no existe")
        return 1
    
    try:
        # Inicializar sistema RAG
        print("Inicializando sistema RAG...")
        rag_system = RAGSystem(knowledge_dir)
        
        # Mostrar estadísticas
        stats = rag_system.get_database_stats()
        print(f"\n=== Estadísticas de la Base de Datos ===")
        print(f"Total de documentos: {stats.get('total_documents', 0)}")
        print(f"Por tipo: {stats.get('by_type', {})}")
        print(f"Ruta de BD: {stats.get('database_path', 'N/A')}")
        
        print("\n✅ Base de datos vectorial inicializada correctamente")
        return 0
        
    except Exception as e:
        print(f"❌ Error inicializando base de datos: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
