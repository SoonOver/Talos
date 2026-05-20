"""
Vector Store - Layer 4
======================
Vector/RAG memory menggunakan ChromaDB + sentence-transformers.
Untuk semantic search dan document retrieval (Fase 3).
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Vector store untuk semantic search.
    Menggunakan ChromaDB + sentence-transformers.
    """
    
    def __init__(self, collection_name: str = "talos_memory"):
        self.collection_name = collection_name
        self.collection = None
        self.embedding_model = None
        self.is_available = False
        self._init_store()
    
    def _init_store(self):
        """Inisialisasi vector store"""
        try:
            import chromadb
            from sentence_transformers import SentenceTransformer
            
            self.client = chromadb.Client()
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            try:
                self.collection = self.client.get_collection(self.collection_name)
            except:
                self.collection = self.client.create_collection(self.collection_name)
            
            self.is_available = True
            logger.info("Vector store initialized")
        except ImportError:
            logger.warning("ChromaDB/sentence-transformers tidak terinstall. RAG tidak tersedia.")
        except Exception as e:
            logger.error(f"Vector store init error: {e}")
    
    def add_text(self, text: str, metadata: Optional[Dict] = None, doc_id: Optional[str] = None):
        """Tambahkan teks ke vector store"""
        if not self.is_available:
            return
        
        try:
            embedding = self.embedding_model.encode(text).tolist()
            self.collection.add(
                embeddings=[embedding],
                documents=[text],
                metadatas=[metadata or {}],
                ids=[doc_id or str(hash(text))]
            )
        except Exception as e:
            logger.error(f"Add text error: {e}")
    
    def search(self, query: str, n_results: int = 5) -> List[Dict]:
        """Cari teks yang mirip dengan query"""
        if not self.is_available:
            return []
        
        try:
            query_embedding = self.embedding_model.encode(query).tolist()
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            documents = []
            for i, doc in enumerate(results['documents'][0]):
                documents.append({
                    "text": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results['distances'] else 0,
                })
            
            return documents
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def delete_collection(self):
        """Hapus collection"""
        if not self.is_available:
            return
        
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(self.collection_name)
        except Exception as e:
            logger.error(f"Delete collection error: {e}")
