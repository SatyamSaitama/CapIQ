"""RAG Agent for semantic search across PPT documents."""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from backend.extraction import PPTToVectorDB
from backend.ingestion.vector_db import VectorDB

logger = logging.getLogger(__name__)


class PPTSearchAgent:
    """Agent for searching and retrieving relevant PPT content."""
    
    def __init__(self, vector_db: Optional[VectorDB] = None):
        """Initialize the search agent.
        
        Args:
            vector_db: Existing VectorDB instance, or None to create new one
        """
        self.vector_db = vector_db or VectorDB()
        self.ingestion = PPTToVectorDB(self.vector_db)
        self.search_history = []
        logger.info("PPT Search Agent initialized")
    
    # ============================================================================
    # INGESTION PHASE: Load 100+ PPTs into Vector DB
    # ============================================================================
    
    def ingest_ppt_library(self, ppt_directory: str, metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """Ingest entire library of PPTs into vector database.
        
        Args:
            ppt_directory: Path to directory containing PPTX files
            metadata: Optional metadata to add to all documents
            
        Returns:
            Statistics dict with ingestion results
        """
        logger.info(f"Starting ingestion of PPT library from: {ppt_directory}")
        
        # Ingest all files recursively
        stats = self.ingestion.ingest_pptx_directory(
            directory=ppt_directory,
            recursive=True,
            metadata=metadata
        )
        
        logger.info(f"✓ Ingestion complete: {stats['files_processed']} files, "
                   f"{stats['total_chunks']} chunks")
        
        return stats
    
    # ============================================================================
    # SEARCH PHASE: Find Relevant Documents
    # ============================================================================
    
    def search(self, query: str, top_k: int = 10, 
               content_type_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for relevant content across all PPTs.
        
        Args:
            query: Search query (natural language)
            top_k: Number of results to return
            content_type_filter: Optional filter ('text', 'table', 'image', 'notes')
            
        Returns:
            List of relevant documents with metadata
        """
        logger.info(f"Searching for: {query}")
        
        # Search vector database
        results = self.vector_db.search(query, k=top_k * 2)  # Get extra for filtering
        
        # Process and filter results
        processed_results = []
        for i, result in enumerate(results[:top_k], 1):
            doc = result.get("doc", {})
            score = result.get("score", 0)
            metadata = result.get("metadata", {})
            
            # Apply content type filter if specified
            if content_type_filter:
                if metadata.get("content_type") != content_type_filter:
                    continue
            
            processed_results.append({
                "rank": i,
                "relevance_score": round(score, 3),
                "content": doc[:500] + "..." if len(doc) > 500 else doc,
                "full_content": doc,
                "source_file": metadata.get("filename"),
                "slide_number": metadata.get("slide_number"),
                "slide_title": metadata.get("slide_title"),
                "content_type": metadata.get("content_type"),
                "layout": metadata.get("layout"),
                "author": metadata.get("author"),
            })
        
        # Log search to history
        self.search_history.append({
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "results_count": len(processed_results),
            "filter": content_type_filter
        })
        
        logger.info(f"Found {len(processed_results)} relevant results")
        return processed_results
    
    # ============================================================================
    # AGENT PHASE: Answer Questions Using Retrieved Content
    # ============================================================================
    
    def answer_question(self, question: str, top_k: int = 5) -> Dict[str, Any]:
        """Answer a question by retrieving and summarizing relevant content.
        
        Args:
            question: User's question
            top_k: Number of documents to retrieve for context
            
        Returns:
            Dictionary with answer and source references
        """
        logger.info(f"Answering question: {question}")
        
        # Search for relevant content
        search_results = self.search(question, top_k=top_k)
        
        if not search_results:
            return {
                "question": question,
                "answer": "No relevant documents found in the PPT library.",
                "sources": [],
                "confidence": 0
            }
        
        # Aggregate relevant information
        sources = []
        context_text = "\n\n".join([
            f"From {r['source_file']} (Slide {r['slide_number']}): {r['content']}"
            for r in search_results
        ])
        
        sources = [
            {
                "file": r["source_file"],
                "slide": r["slide_number"],
                "title": r["slide_title"],
                "relevance": r["relevance_score"],
                "type": r["content_type"]
            }
            for r in search_results
        ]
        
        return {
            "question": question,
            "context": context_text,
            "sources": sources,
            "relevance_score": round(search_results[0]["relevance_score"], 3) if search_results else 0,
            "total_documents_found": len(search_results)
        }
    
    # ============================================================================
    # FILTERING & ADVANCED SEARCH
    # ============================================================================
    
    def search_by_type(self, query: str, content_type: str = "text", 
                       top_k: int = 10) -> List[Dict[str, Any]]:
        """Search for specific content type.
        
        Args:
            query: Search query
            content_type: 'text', 'table', 'image', or 'notes'
            top_k: Number of results
            
        Returns:
            Filtered search results
        """
        logger.info(f"Searching {content_type} content for: {query}")
        return self.search(query, top_k=top_k, content_type_filter=content_type)
    
    def search_text_only(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search for text content only."""
        return self.search_by_type(query, "text", top_k)
    
    def search_tables_only(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search for tables only."""
        return self.search_by_type(query, "table", top_k)
    
    def search_images_only(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search for image descriptions only."""
        return self.search_by_type(query, "image", top_k)
    
    def search_notes_only(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search for speaker notes only."""
        return self.search_by_type(query, "notes", top_k)
    
    # ============================================================================
    # STATISTICS & REPORTING
    # ============================================================================
    
    def get_library_stats(self) -> Dict[str, Any]:
        """Get statistics about the ingested library."""
        return {
            "search_history_count": len(self.search_history),
            "recent_searches": self.search_history[-5:] if self.search_history else [],
            "vector_db_path": self.vector_db.persist_directory
        }
    
    def get_search_history(self) -> List[Dict[str, Any]]:
        """Get search history."""
        return self.search_history
    
    def clear_search_history(self):
        """Clear search history."""
        self.search_history = []
        logger.info("Search history cleared")


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_ppt_search_agent(ppt_directory: str, 
                            metadata: Optional[Dict] = None) -> PPTSearchAgent:
    """Create and initialize a search agent with PPT library.
    
    Quick setup function to get started immediately.
    
    Args:
        ppt_directory: Directory containing PPT files
        metadata: Optional metadata for all documents
        
    Returns:
        Initialized PPTSearchAgent ready to search
    """
    logger.info("Creating PPT Search Agent...")
    
    # Create agent
    agent = PPTSearchAgent()
    
    # Ingest library
    stats = agent.ingest_ppt_library(ppt_directory, metadata)
    
    logger.info(f"✓ Search Agent ready with {stats['total_chunks']} chunks from "
               f"{stats['files_processed']} files")
    
    return agent
