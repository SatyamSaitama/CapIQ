"""Advanced AI Agent with reasoning for PPT search and retrieval."""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import json

from backend.extraction.search_agent import PPTSearchAgent

logger = logging.getLogger(__name__)


@dataclass
class QueryIntent:
    """Parsed query intent."""
    intent_type: str  # "search", "compare", "summarize", "list"
    keywords: List[str]
    content_type: Optional[str]  # "text", "table", "image", "notes"
    filters: Dict[str, Any]


class PPTReasoningAgent:
    """Advanced agent with reasoning for intelligent document search.
    
    This agent can:
    - Understand user intent
    - Extract keywords and filters
    - Search efficiently
    - Rank and summarize results
    - Answer complex questions
    """
    
    def __init__(self, search_agent: Optional[PPTSearchAgent] = None):
        """Initialize reasoning agent.
        
        Args:
            search_agent: Existing search agent, or None to create new
        """
        self.search_agent = search_agent or PPTSearchAgent()
        logger.info("Reasoning Agent initialized")
    
    # ============================================================================
    # INTENT DETECTION
    # ============================================================================
    
    def parse_query_intent(self, query: str) -> QueryIntent:
        """Parse user query to understand intent and extract parameters.
        
        Args:
            query: User's natural language query
            
        Returns:
            QueryIntent with parsed information
        """
        query_lower = query.lower()
        
        # Detect intent type
        intent_type = "search"
        if any(w in query_lower for w in ["compare", "difference", "vs", "versus"]):
            intent_type = "compare"
        elif any(w in query_lower for w in ["summarize", "summary", "overview"]):
            intent_type = "summarize"
        elif any(w in query_lower for w in ["list", "all", "show all"]):
            intent_type = "list"
        elif any(w in query_lower for w in ["find", "search", "look for"]):
            intent_type = "search"
        
        # Detect content type filter
        content_type = None
        if any(w in query_lower for w in ["table", "data", "chart"]):
            content_type = "table"
        elif any(w in query_lower for w in ["image", "figure", "diagram", "chart"]):
            content_type = "image"
        elif any(w in query_lower for w in ["notes", "note", "speaker notes"]):
            content_type = "notes"
        else:
            content_type = "text"
        
        # Extract keywords (remove stop words)
        stop_words = {"the", "a", "an", "and", "or", "is", "are", "was", "were",
                     "what", "where", "when", "why", "how", "find", "show", "list",
                     "search", "look", "for", "in", "on", "at", "from", "to"}
        
        keywords = [w.strip('.,?!;:') for w in query.split() 
                   if w.lower() not in stop_words and len(w) > 2]
        
        return QueryIntent(
            intent_type=intent_type,
            keywords=keywords,
            content_type=content_type,
            filters={}
        )
    
    # ============================================================================
    # INTELLIGENT SEARCH
    # ============================================================================
    
    def search_with_reasoning(self, query: str, top_k: int = 10) -> Dict[str, Any]:
        """Search using reasoning about intent.
        
        Args:
            query: User's query
            top_k: Number of results
            
        Returns:
            Results with reasoning explanation
        """
        logger.info(f"Reasoning search: {query}")
        
        # Parse intent
        intent = self.parse_query_intent(query)
        
        logger.info(f"Detected intent: {intent.intent_type}, content: {intent.content_type}")
        
        # Execute appropriate search
        if intent.content_type:
            results = self.search_agent.search_by_type(
                query, 
                content_type=intent.content_type,
                top_k=top_k
            )
        else:
            results = self.search_agent.search(query, top_k=top_k)
        
        return {
            "query": query,
            "intent": intent.intent_type,
            "content_type_filter": intent.content_type,
            "keywords_used": intent.keywords,
            "results": results,
            "result_count": len(results),
            "reasoning": f"Query intent detected as '{intent.intent_type}'. "
                        f"Searching for: {', '.join(intent.keywords)}. "
                        f"Content type: {intent.content_type or 'all types'}."
        }
    
    # ============================================================================
    # MULTI-DOCUMENT REASONING
    # ============================================================================
    
    def compare_documents(self, topic1: str, topic2: str, 
                         top_k: int = 5) -> Dict[str, Any]:
        """Compare content across documents.
        
        Args:
            topic1: First topic to search
            topic2: Second topic to search
            top_k: Number of results per search
            
        Returns:
            Comparison analysis
        """
        logger.info(f"Comparing: {topic1} vs {topic2}")
        
        results1 = self.search_agent.search(topic1, top_k=top_k)
        results2 = self.search_agent.search(topic2, top_k=top_k)
        
        # Extract unique sources
        sources1 = set(r["source_file"] for r in results1)
        sources2 = set(r["source_file"] for r in results2)
        
        return {
            "comparison": f"{topic1} vs {topic2}",
            "topic1": {
                "query": topic1,
                "results_count": len(results1),
                "documents": list(sources1),
                "top_relevance": results1[0]["relevance_score"] if results1 else 0
            },
            "topic2": {
                "query": topic2,
                "results_count": len(results2),
                "documents": list(sources2),
                "top_relevance": results2[0]["relevance_score"] if results2 else 0
            },
            "documents_in_both": list(sources1 & sources2),
            "unique_to_topic1": list(sources1 - sources2),
            "unique_to_topic2": list(sources2 - sources1),
            "results1": results1,
            "results2": results2
        }
    
    # ============================================================================
    # COMPLEX QUESTION ANSWERING
    # ============================================================================
    
    def answer_complex_question(self, question: str) -> Dict[str, Any]:
        """Answer complex questions using multi-step reasoning.
        
        Args:
            question: Complex question
            
        Returns:
            Comprehensive answer with sources
        """
        logger.info(f"Answering complex question: {question}")
        
        # Step 1: Parse intent
        intent = self.parse_query_intent(question)
        
        # Step 2: Search with reasoning
        reasoning_result = self.search_with_reasoning(question, top_k=10)
        results = reasoning_result["results"]
        
        if not results:
            return {
                "question": question,
                "answer": "No relevant documents found.",
                "confidence": 0,
                "sources": [],
                "reasoning": "No documents matched the query criteria."
            }
        
        # Step 3: Aggregate information
        sources = [
            {
                "file": r["source_file"],
                "slide": r["slide_number"],
                "title": r["slide_title"],
                "type": r["content_type"],
                "relevance": r["relevance_score"]
            }
            for r in results[:3]
        ]
        
        # Step 4: Build answer
        key_insights = [r["content"][:200] for r in results[:3]]
        
        return {
            "question": question,
            "intent": intent.intent_type,
            "key_insights": key_insights,
            "sources": sources,
            "confidence": round(results[0]["relevance_score"], 3) if results else 0,
            "total_documents_found": len(results),
            "reasoning": (
                f"Intent: {intent.intent_type}. "
                f"Keywords: {', '.join(intent.keywords[:3])}. "
                f"Found {len(results)} relevant documents. "
                f"Top source: {results[0]['source_file']} (Slide {results[0]['slide_number']})"
            )
        }
    
    # ============================================================================
    # BATCH OPERATIONS
    # ============================================================================
    
    def batch_search(self, queries: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        """Execute multiple searches.
        
        Args:
            queries: List of queries
            top_k: Results per query
            
        Returns:
            List of search results
        """
        logger.info(f"Batch searching {len(queries)} queries")
        
        results = []
        for query in queries:
            result = self.search_with_reasoning(query, top_k=top_k)
            results.append(result)
        
        return results
    
    # ============================================================================
    # INSIGHTS & RECOMMENDATIONS
    # ============================================================================
    
    def get_document_recommendations(self, user_interest: str, 
                                     top_k: int = 10) -> Dict[str, Any]:
        """Recommend documents based on user interest.
        
        Args:
            user_interest: User's area of interest
            top_k: Number of recommendations
            
        Returns:
            Personalized recommendations
        """
        logger.info(f"Getting recommendations for: {user_interest}")
        
        results = self.search_agent.search(user_interest, top_k=top_k)
        
        return {
            "interest": user_interest,
            "recommendations": results,
            "recommendation_count": len(results),
            "top_document": results[0]["source_file"] if results else None,
            "message": f"Found {len(results)} documents relevant to {user_interest}"
        }
    
    # ============================================================================
    # SUMMARY & STATISTICS
    # ============================================================================
    
    def get_full_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics."""
        return {
            "library_stats": self.search_agent.get_library_stats(),
            "search_history": self.search_agent.get_search_history(),
            "agent_type": "Reasoning Agent",
            "capabilities": [
                "Intent detection",
                "Intelligent search",
                "Document comparison",
                "Complex Q&A",
                "Batch operations",
                "Recommendations"
            ]
        }
