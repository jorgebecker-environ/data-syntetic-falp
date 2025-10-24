from __future__ import annotations

import json
import os
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import PyPDF2


class RAGSystem:
    def __init__(self, knowledge_dir: Path = Path("knowledge")):
        self.knowledge_dir = knowledge_dir
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Configurar ChromaDB - soporte para cliente remoto y local
        chroma_host = os.getenv("CHROMA_HOST", "localhost")
        chroma_port = int(os.getenv("CHROMA_PORT", "8000"))
        
        if chroma_host != "localhost":
            # Cliente remoto para docker-compose
            self.client = chromadb.HttpClient(
                host=chroma_host,
                port=chroma_port,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
        else:
            # Cliente local para desarrollo
            self.db_path = knowledge_dir / "vector_db" / "chroma_db"
            self.db_path.mkdir(parents=True, exist_ok=True)
            
            self.client = chromadb.PersistentClient(
                path=str(self.db_path),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
        
        # Colección para documentos médicos
        self.collection_name = "medical_documents"
        self.collection = None
        
        try:
            # Intentar obtener la colección existente
            self.collection = self.client.get_collection(self.collection_name)
            print(f"Colección '{self.collection_name}' encontrada")
        except Exception as e1:
            print(f"Colección no encontrada: {e1}")
            # Crear colección si no existe
            try:
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "Documentos médicos y guías clínicas"}
                )
                print(f"Colección '{self.collection_name}' creada exitosamente")
            except Exception as e2:
                print(f"Error creando colección: {e2}")
                # Si falla la creación, intentar obtener de nuevo (puede que ya exista)
                try:
                    self.collection = self.client.get_collection(self.collection_name)
                    print(f"Colección '{self.collection_name}' obtenida después del error")
                except Exception as e3:
                    print(f"Error crítico: No se pudo obtener ni crear la colección: {e3}")
                    # Intentar usar cualquier colección existente
                    try:
                        collections = self.client.list_collections()
                        if collections:
                            self.collection = collections[0]
                            print(f"Usando colección existente: {collections[0].name}")
                        else:
                            print("Warning: No se pudo inicializar ChromaDB, funcionando sin RAG")
                            self.collection = None
                    except Exception as e4:
                        print(f"Error final: {e4}")
                        print("Warning: No se pudo inicializar ChromaDB, funcionando sin RAG")
                        self.collection = None
        
        self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Carga y procesa todos los documentos de conocimiento."""
        if self.collection is None:
            print("Warning: ChromaDB no disponible, saltando carga de conocimiento")
            return
            
        try:
            # Verificar si ya hay documentos en la BD
            existing_docs = self.collection.count()
            if existing_docs > 0:
                print(f"Base de datos vectorial ya contiene {existing_docs} documentos")
                return
        except Exception as e:
            print(f"Warning: Error verificando documentos existentes: {e}")
            # Continuar con la carga aunque falle la verificación
        
        print("Inicializando base de datos vectorial...")
        
        # Cargar PDFs de guidelines
        guidelines_dir = self.knowledge_dir / "guidelines"
        if guidelines_dir.exists():
            for pdf_file in guidelines_dir.glob("*.pdf"):
                self._process_pdf(pdf_file, doc_type="guideline")

        # Cargar PDFs de manuales
        manuals_dir = self.knowledge_dir / "manuals"
        if manuals_dir.exists():
            for pdf_file in manuals_dir.glob("*.pdf"):
                self._process_pdf(pdf_file, doc_type="manual")

        # Cargar templates JSON
        templates_dir = self.knowledge_dir / "templates"
        if templates_dir.exists():
            for json_file in templates_dir.glob("*.json"):
                self._process_json_template(json_file)
        
        total_docs = self.collection.count()
        print(f"Base de datos vectorial inicializada con {total_docs} documentos")

    def _process_pdf(self, pdf_path: Path, doc_type: str = "pdf"):
        """Extrae texto de PDF y almacena en ChromaDB."""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                # Dividir en chunks de ~500 caracteres
                chunks = self._split_text_into_chunks(text, chunk_size=500)
                
                # Preparar datos para ChromaDB
                ids = []
                documents = []
                metadatas = []
                
                for i, chunk in enumerate(chunks):
                    chunk_id = f"{pdf_path.stem}_chunk_{i}"
                    ids.append(chunk_id)
                    documents.append(chunk)
                    metadatas.append({
                        'source': str(pdf_path),
                        'type': doc_type,
                        'chunk_index': i,
                        'total_chunks': len(chunks),
                        'filename': pdf_path.name,
                        'specialty': self._extract_specialty_from_filename(pdf_path.name)
                    })
                
                # Insertar en ChromaDB
                self.collection.add(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas
                )
                
                print(f"Procesado {pdf_path.name}: {len(chunks)} chunks")
                    
        except Exception as e:
            print(f"Error procesando PDF {pdf_path}: {e}")

    def _process_json_template(self, json_path: Path):
        """Procesa templates JSON de casos clínicos."""
        try:
            with open(json_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            # Convertir a texto para embedding
            text = json.dumps(data, ensure_ascii=False, indent=2)
            
            doc_id = f"{json_path.stem}_template"
            
            # Insertar en ChromaDB
            self.collection.add(
                ids=[doc_id],
                documents=[text],
                metadatas=[{
                    'source': str(json_path),
                    'type': 'template',
                    'filename': json_path.name,
                    'specialty': data.get('caso_tipo', 'unknown'),
                    'template_type': 'clinical_case'
                }]
            )
            
            print(f"Procesado template {json_path.name}")
            
        except Exception as e:
            print(f"Error procesando template {json_path}: {e}")
    
    def _extract_specialty_from_filename(self, filename: str) -> str:
        """Extrae especialidad del nombre del archivo."""
        filename_lower = filename.lower()
        if 'prostata' in filename_lower or 'prostate' in filename_lower:
            return 'urologia'
        elif 'mama' in filename_lower or 'breast' in filename_lower:
            return 'oncologia_mama'
        elif 'pulmon' in filename_lower or 'lung' in filename_lower:
            return 'neumologia'
        elif 'colon' in filename_lower or 'colorectal' in filename_lower:
            return 'gastroenterologia'
        else:
            return 'general'

    def _split_text_into_chunks(self, text: str, chunk_size: int = 500) -> List[str]:
        """Divide texto en chunks de tamaño fijo."""
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        
        for word in words:
            if current_size + len(word) + 1 > chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_size = len(word)
            else:
                current_chunk.append(word)
                current_size += len(word) + 1
                
        if current_chunk:
            chunks.append(' '.join(current_chunk))
            
        return chunks

    def search_relevant_context(self, query: str, top_k: int = 5, specialty: str = None) -> List[Dict]:
        """Busca contexto relevante para una consulta usando ChromaDB."""
        try:
            # Preparar filtros de metadatos
            where_filter = {}
            if specialty:
                where_filter['specialty'] = specialty
            
            # Buscar en ChromaDB
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=where_filter if where_filter else None
            )
            
            # Formatear resultados
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        'text': doc,
                        'metadata': results['metadatas'][0][i],
                        'similarity': results['distances'][0][i] if results['distances'] else 0.0,
                        'id': results['ids'][0][i]
                    })
            
            return formatted_results
            
        except Exception as e:
            print(f"Error en búsqueda vectorial: {e}")
            return []

    def get_clinical_context(self, case_type: str, specific_query: str = "") -> str:
        """Obtiene contexto clínico específico para un tipo de caso."""
        # Mapeo de tipos de caso a especialidades
        specialty_map = {
            'prostata': 'urologia',
            'mama': 'oncologia_mama',
            'pulmon': 'neumologia',
            'colon': 'gastroenterologia'
        }
        
        specialty = specialty_map.get(case_type, None)
        
        # Consultas específicas por tipo de caso
        queries = {
            'prostata': [
                f"cáncer de próstata staging TNM Gleason PSA {specific_query}",
                f"tratamiento próstata radioterapia quimioterapia hormonoterapia {specific_query}",
                f"comorbilidades próstata edad ECOG {specific_query}"
            ],
            'mama': [
                f"cáncer de mama staging TNM subtipo molecular {specific_query}",
                f"tratamiento mama cirugía quimioterapia radioterapia {specific_query}",
                f"receptores hormonales HER2 Ki67 {specific_query}"
            ]
        }
        
        if case_type not in queries:
            return ""
            
        all_contexts = []
        for query in queries[case_type]:
            results = self.search_relevant_context(query, top_k=3, specialty=specialty)
            for result in results:
                source = result['metadata'].get('filename', 'unknown')
                all_contexts.append(f"[{source}] {result['text']}")
                
        return "\n\n".join(all_contexts[:10])  # Limitar a 10 chunks

    def get_case_template(self, case_type: str) -> Optional[Dict]:
        """Obtiene template de caso clínico si existe."""
        try:
            results = self.collection.query(
                query_texts=[f"template {case_type}"],
                n_results=1,
                where={"type": "template", "specialty": case_type}
            )
            
            if results['documents'] and results['documents'][0]:
                template_text = results['documents'][0][0]
                return json.loads(template_text)
            
            return None
            
        except Exception as e:
            print(f"Error obteniendo template: {e}")
            return None
    
    def get_database_stats(self) -> Dict:
        """Retorna estadísticas de la base de datos vectorial."""
        if self.collection is None:
            return {
                'total_documents': 0,
                'by_type': {},
                'collection_name': self.collection_name,
                'chroma_host': os.getenv('CHROMA_HOST', 'localhost'),
                'status': 'disabled',
                'message': 'ChromaDB no disponible'
            }
            
        try:
            total_docs = self.collection.count()
            
            # Contar por tipo
            type_counts = {}
            try:
                results = self.collection.get()
                if results and 'metadatas' in results:
                    for metadata in results['metadatas']:
                        if metadata and isinstance(metadata, dict):
                            doc_type = metadata.get('type', 'unknown')
                            type_counts[doc_type] = type_counts.get(doc_type, 0) + 1
            except Exception as e:
                print(f"Warning: Error obteniendo metadatos: {e}")
            
            return {
                'total_documents': total_docs,
                'by_type': type_counts,
                'collection_name': self.collection_name,
                'chroma_host': os.getenv('CHROMA_HOST', 'localhost'),
                'status': 'ok'
            }
            
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {
                'error': str(e),
                'total_documents': 0,
                'by_type': {},
                'collection_name': self.collection_name,
                'chroma_host': os.getenv('CHROMA_HOST', 'localhost'),
                'status': 'error'
            }
