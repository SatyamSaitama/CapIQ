"""Complete Guide: Running PPT Search Agent with 100+ Documents

This guide shows how to:
1. Load 100+ PPTs into a searchable vector database
2. Create an AI agent that can search and retrieve documents
3. Answer questions using retrieved content
4. Compare documents
5. Get recommendations
"""

import logging
from backend.extraction.search_agent import PPTSearchAgent, create_ppt_search_agent
from backend.extraction.reasoning_agent import PPTReasoningAgent
from backend.ingestion.vector_db import VectorDB

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# STEP 1: SETUP & INGESTION
# ============================================================================

def setup_search_system():
    """Setup complete search system with 100+ PPTs."""
    
    print("\n" + "="*80)
    print("STEP 1: Setting up PPT Search System")
    print("="*80)
    
    # Method 1: Quick setup (recommended)
    agent = create_ppt_search_agent(
        ppt_directory="Resources/PPTs/",
        metadata={
            "knowledge_base": "Corporate Training",
            "department": "Training & Development",
            "year": 2024
        }
    )
    
    print("\n✓ Search system ready!")
    print("  Agent can now search across your PPT library")
    
    return agent


# ============================================================================
# STEP 2: BASIC SEARCH
# ============================================================================

def example_basic_search(agent: PPTSearchAgent):
    """Example 1: Basic semantic search."""
    
    print("\n" + "="*80)
    print("EXAMPLE 1: Basic Semantic Search")
    print("="*80)
    
    query = "patient optimization strategies"
    print(f"\nSearching for: '{query}'")
    print("-" * 80)
    
    results = agent.search(query, top_k=5)
    
    for result in results:
        print(f"\n#{result['rank']} | Score: {result['relevance_score']}")
        print(f"Source: {result['source_file']}")
        print(f"Slide: {result['slide_number']} - {result['slide_title']}")
        print(f"Type: {result['content_type']}")
        print(f"Content: {result['content'][:300]}...")


# ============================================================================
# STEP 3: FILTERED SEARCH
# ============================================================================

def example_filtered_search(agent: PPTSearchAgent):
    """Example 2: Search by content type."""
    
    print("\n" + "="*80)
    print("EXAMPLE 2: Filtered Search by Content Type")
    print("="*80)
    
    # Search for TEXT only
    print("\n📄 Searching for TEXT content about 'treatment':")
    text_results = agent.search_text_only("treatment approaches", top_k=3)
    print(f"Found {len(text_results)} text results")
    for r in text_results:
        print(f"  - {r['source_file']}: {r['content'][:100]}...")
    
    # Search for TABLES only
    print("\n📊 Searching for TABLES about 'data':")
    table_results = agent.search_tables_only("patient data statistics", top_k=3)
    print(f"Found {len(table_results)} table results")
    
    # Search for IMAGES only
    print("\n🖼️  Searching for IMAGE descriptions:")
    image_results = agent.search_images_only("disease mechanism diagram", top_k=3)
    print(f"Found {len(image_results)} image results")


# ============================================================================
# STEP 4: QUESTION ANSWERING
# ============================================================================

def example_q_and_a(agent: PPTSearchAgent):
    """Example 3: Answer questions."""
    
    print("\n" + "="*80)
    print("EXAMPLE 3: Question Answering")
    print("="*80)
    
    questions = [
        "What are the key patient demographics?",
        "What is the treatment protocol?",
        "What are the expected outcomes?",
    ]
    
    for question in questions:
        print(f"\n❓ Question: {question}")
        print("-" * 80)
        
        answer = agent.answer_question(question, top_k=3)
        
        print(f"Found in {answer['total_documents_found']} documents")
        print(f"Top relevance: {answer['relevance_score']}")
        
        print("\nSources:")
        for source in answer['sources']:
            print(f"  - {source['file']} (Slide {source['slide']})")
            print(f"    Relevance: {source['relevance']}")


# ============================================================================
# STEP 5: REASONING AGENT
# ============================================================================

def example_reasoning_agent(agent: PPTSearchAgent):
    """Example 4: Use AI reasoning agent."""
    
    print("\n" + "="*80)
    print("EXAMPLE 4: AI Reasoning Agent")
    print("="*80)
    
    reasoning_agent = PPTReasoningAgent(agent)
    
    # Example 1: Intent detection
    print("\n🧠 Intelligent Search with Intent Detection:")
    print("-" * 80)
    
    queries = [
        "Find information about patient demographics",
        "Show me all tables with data",
        "Compare treatment options",
        "List all key insights about safety",
    ]
    
    for query in queries:
        print(f"\nQuery: '{query}'")
        result = reasoning_agent.search_with_reasoning(query)
        print(f"Intent: {result['intent']}")
        print(f"Content Type: {result['content_type_filter']}")
        print(f"Keywords: {', '.join(result['keywords_used'][:3])}")
        print(f"Results: {result['result_count']} found")
        print(f"Reasoning: {result['reasoning']}")


# ============================================================================
# STEP 6: COMPLEX OPERATIONS
# ============================================================================

def example_complex_operations(agent: PPTSearchAgent):
    """Example 5: Complex multi-document operations."""
    
    print("\n" + "="*80)
    print("EXAMPLE 5: Complex Operations")
    print("="*80)
    
    reasoning_agent = PPTReasoningAgent(agent)
    
    # Compare documents
    print("\n📊 Document Comparison:")
    print("-" * 80)
    comparison = reasoning_agent.compare_documents(
        "patient benefits",
        "side effects",
        top_k=5
    )
    print(f"Comparing: {comparison['comparison']}")
    print(f"Topic 1 Results: {comparison['topic1']['results_count']}")
    print(f"Topic 2 Results: {comparison['topic2']['results_count']}")
    print(f"Documents in both: {comparison['documents_in_both']}")
    
    # Complex question
    print("\n🔍 Complex Question Answering:")
    print("-" * 80)
    complex_answer = reasoning_agent.answer_complex_question(
        "What are the clinical benefits for pediatric patients with spinal muscular atrophy?"
    )
    print(f"Question: {complex_answer['question']}")
    print(f"Intent: {complex_answer['intent']}")
    print(f"Confidence: {complex_answer['confidence']}")
    print(f"Documents Found: {complex_answer['total_documents_found']}")
    print(f"Top Sources: {[s['file'] for s in complex_answer['sources'][:2]]}")


# ============================================================================
# STEP 7: BATCH OPERATIONS
# ============================================================================

def example_batch_operations(agent: PPTSearchAgent):
    """Example 6: Batch search multiple queries."""
    
    print("\n" + "="*80)
    print("EXAMPLE 6: Batch Operations")
    print("="*80)
    
    reasoning_agent = PPTReasoningAgent(agent)
    
    queries = [
        "What is spinal muscular atrophy?",
        "How does gene therapy work?",
        "What are enrollment criteria?",
        "What are adverse events?",
        "What is the long-term outlook?",
    ]
    
    print(f"\nBatch searching {len(queries)} queries...")
    print("-" * 80)
    
    results = reasoning_agent.batch_search(queries, top_k=3)
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['query']}")
        print(f"   Intent: {result['intent']}")
        print(f"   Results: {result['result_count']}")


# ============================================================================
# STEP 8: RECOMMENDATIONS
# ============================================================================

def example_recommendations(agent: PPTSearchAgent):
    """Example 7: Get recommendations."""
    
    print("\n" + "="*80)
    print("EXAMPLE 7: Recommendations")
    print("="*80)
    
    reasoning_agent = PPTReasoningAgent(agent)
    
    interests = [
        "Clinical trials and enrollment",
        "Patient management strategies",
        "Healthcare provider education"
    ]
    
    for interest in interests:
        print(f"\n💡 Recommendations for '{interest}':")
        print("-" * 80)
        
        recs = reasoning_agent.get_document_recommendations(interest, top_k=5)
        print(f"Found {recs['recommendation_count']} relevant documents")
        
        for rec in recs['recommendations'][:3]:
            print(f"  - {rec['source_file']} (Score: {rec['relevance_score']})")


# ============================================================================
# STEP 9: STATISTICS
# ============================================================================

def example_statistics(agent: PPTSearchAgent):
    """Example 8: View statistics."""
    
    print("\n" + "="*80)
    print("EXAMPLE 8: Statistics")
    print("="*80)
    
    stats = agent.get_library_stats()
    
    print(f"\n📈 Library Statistics:")
    print(f"  Search History: {stats['search_history_count']} searches")
    print(f"  Vector DB: {stats['vector_db_path']}")
    
    if stats['recent_searches']:
        print(f"\n📝 Recent Searches:")
        for search in stats['recent_searches'][-3:]:
            print(f"  - {search['query']}: {search['results_count']} results")


# ============================================================================
# PRODUCTION USAGE
# ============================================================================

def production_workflow():
    """Production-ready workflow example."""
    
    print("\n" + "="*80)
    print("PRODUCTION WORKFLOW")
    print("="*80)
    
    # Step 1: Setup
    print("\n[1/5] Setting up search system...")
    agent = create_ppt_search_agent(
        ppt_directory="Resources/PPTs/",
        metadata={"source": "Corporate Knowledge Base"}
    )
    
    # Step 2: User queries
    print("[2/5] Processing user queries...")
    user_queries = [
        "What information do we have about patient demographics?",
        "Find all treatment protocols",
        "Show me safety data",
    ]
    
    reasoning_agent = PPTReasoningAgent(agent)
    results_list = reasoning_agent.batch_search(user_queries, top_k=5)
    
    # Step 3: Generate insights
    print("[3/5] Generating insights...")
    for result in results_list:
        print(f"✓ Query: {result['query'][:50]}...")
        print(f"  Found: {result['result_count']} relevant documents")
    
    # Step 4: Answer complex questions
    print("[4/5] Answering complex questions...")
    complex_q = "Based on our presentation library, what is our value proposition?"
    answer = reasoning_agent.answer_complex_question(complex_q)
    print(f"✓ Confidence: {answer['confidence']}")
    print(f"  Sources: {len(answer['sources'])} documents")
    
    # Step 5: Report
    print("[5/5] Generating report...")
    print(f"\n📊 Summary:")
    print(f"  Total queries processed: {len(user_queries)}")
    print(f"  Total documents retrieved: {sum(r['result_count'] for r in results_list)}")
    print(f"  System ready for production use ✓")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("PPT SEARCH AGENT - COMPLETE GUIDE")
    print("="*80)
    
    # Setup
    agent = setup_search_system()
    
    # Run examples
    example_basic_search(agent)
    example_filtered_search(agent)
    example_q_and_a(agent)
    example_reasoning_agent(agent)
    example_complex_operations(agent)
    example_batch_operations(agent)
    example_recommendations(agent)
    example_statistics(agent)
    
    # Production workflow
    print("\n" + "-"*80)
    production_workflow()
    
    print("\n" + "="*80)
    print("GUIDE COMPLETE!")
    print("="*80)
    print("\nYou now have a fully functional PPT search system that can:")
    print("  ✓ Search across 100+ PPTs")
    print("  ✓ Filter by content type (text, tables, images, notes)")
    print("  ✓ Answer complex questions")
    print("  ✓ Compare documents")
    print("  ✓ Provide recommendations")
    print("  ✓ Use AI reasoning for intelligent search")
    print("\n")
