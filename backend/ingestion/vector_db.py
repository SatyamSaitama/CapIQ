"""Vector database (Chroma) interface."""

from typing import List, Dict, Any, Optional
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
import os

from backend.config import CHROMA_DB_PATH
from backend.schemas import KnowledgeSource, ContentChunk


class SimpleEmbeddings(Embeddings):
    """Simple embedding using Claude API."""
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed documents using simple vector representation."""
        # For demo purposes, using simple tf-idf like approach
        # In production, use proper embedding service
        return [self._embed_text(text) for text in texts]
    
    def embed_query(self, text: str) -> List[float]:
        """Embed query text."""
        return self._embed_text(text)
    
    def _embed_text(self, text: str) -> List[float]:
        """Create a simple embedding (for demo)."""
        # This is a placeholder. In production, use Claude embeddings or similar
        import hashlib
        
        # Create a simple deterministic embedding based on text hash
        hash_value = hashlib.md5(text.encode()).digest()
        # Convert to vector of size 384
        embedding = []
        for i in range(384):
            byte_val = hash_value[i % len(hash_value)]
            embedding.append(float(byte_val) / 255.0 * 2.0 - 1.0)
        
        return embedding


class VectorDB:
    """Interface to Chroma vector database."""
    
    def __init__(self, persist_directory: str = CHROMA_DB_PATH):
        """Initialize Chroma database."""
        self.persist_directory = persist_directory
        self.embeddings = SimpleEmbeddings()
        self.db: Optional[Chroma] = None
        self._init_db()
    
    def _init_db(self):
        """Initialize the Chroma database."""
        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            self.db = Chroma(
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
        except Exception as e:
            # Fallback to in-memory database
            import logging
            logging.warning(f"Could not use persistent Chroma DB: {e}. Using in-memory.")
            self.db = Chroma(embedding_function=self.embeddings)
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """Add documents to the vector database."""
        if self.db is None:
            raise RuntimeError("Database not initialized")
        
        return self.db.add_texts(
            texts=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def search(
        self,
        query: str,
        k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for documents similar to query."""
        if self.db is None:
            raise RuntimeError("Database not initialized")
        
        # Search with similarity
        results = self.db.similarity_search_with_score(query, k=k)
        
        # Format results
        formatted = []
        for doc, score in results:
            formatted.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": score
            })
        
        return formatted
    
    def delete_all(self):
        """Delete all documents from the database."""
        if self.db is None:
            raise RuntimeError("Database not initialized")
        
        # Clear the Chroma collection
        try:
            self.db._collection.delete(where={})
        except Exception as e:
            import logging
            logging.warning(f"Could not delete all documents: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        if self.db is None:
            raise RuntimeError("Database not initialized")
        
        try:
            count = self.db._collection.count()
        except:
            count = 0
        
        return {
            "document_count": count,
            "persist_directory": self.persist_directory
        }
