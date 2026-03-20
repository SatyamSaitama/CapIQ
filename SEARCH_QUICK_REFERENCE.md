# PPT Search Agent - Quick Command Reference

## 🚀 Quick Start (3 steps)

```python
# Step 1: Import and setup (load all 100+ PPTs)
from backend.extraction import create_ppt_search_agent
agent = create_ppt_search_agent("Resources/PPTs/")

# Step 2: Search
results = agent.search("patient demographics")

# Step 3: Use reasoning agent
from backend.extraction import PPTReasoningAgent
reasoning = PPTReasoningAgent(agent)
answer = reasoning.answer_complex_question("What are benefits?")
```

---

## Basic Search Commands

### Simple Search
```python
results = agent.search("treatment protocol", top_k=10)
for r in results:
    print(f"Score: {r['relevance_score']} - {r['source_file']}")
```

### Text-Only Search
```python
results = agent.search_text_only("demographics")
```

### Table Search
```python
results = agent.search_tables_only("patient data")
```

### Image Search
```python
results = agent.search_images_only("disease mechanism")
```

### Speaker Notes Search
```python
results = agent.search_notes_only("key discussion points")
```

---

## Reasoning Agent Commands

### Smart Search (Intent Detection)
```python
from backend.extraction import PPTReasoningAgent
reasoning = PPTReasoningAgent(agent)

result = reasoning.search_with_reasoning("Show all tables about data")
print(f"Intent: {result['intent']}")
print(f"Results: {result['result_count']}")
```

### Answer Questions
```python
answer = reasoning.answer_complex_question(
    "What are the clinical benefits?"
)
print(f"Confidence: {answer['confidence']}")
print(f"Sources: {[s['file'] for s in answer['sources']]}")
```

### Compare Documents
```python
comparison = reasoning.compare_documents(
    "benefits",
    "side effects",
    top_k=5
)
print(f"Common documents: {comparison['documents_in_both']}")
```

### Batch Search
```python
queries = ["What is X?", "How does Y work?", "List Z"]
results = reasoning.batch_search(queries)
for r in results:
    print(f"{r['query']}: {r['result_count']} results")
```

### Get Recommendations
```python
recs = reasoning.get_document_recommendations(
    "Clinical trial management"
)
for rec in recs['recommendations']:
    print(f"- {rec['source_file']}")
```

---

## Data Loading & Ingestion

### Load All PPTs
```python
agent = create_ppt_search_agent(
    ppt_directory="Resources/PPTs/",
    metadata={"knowledge_base": "Training"}
)
```

### Manual Ingestion
```python
stats = agent.ingest_ppt_library(
    "Resources/PPTs/",
    metadata={"department": "Training"}
)
print(f"Ingested: {stats['total_chunks']} chunks from {stats['files_processed']} files")
```

### Check Ingestion Stats
```python
ingestion_stats = agent.ingest_ppt_library("Resources/PPTs/")
print(f"Files processed: {ingestion_stats['files_processed']}")
print(f"Total chunks: {ingestion_stats['total_chunks']}")
print(f"Errors: {ingestion_stats['files_failed']}")
```

---

## Result Processing

### Access Search Results
```python
results = agent.search("query", top_k=5)

for r in results:
    print(f"\n--- Result #{r['rank']} ---")
    print(f"Match Score: {r['relevance_score']}")
    print(f"Source: {r['source_file']}")
    print(f"Slide: {r['slide_number']} - {r['slide_title']}")
    print(f"Type: {r['content_type']}")
    print(f"Content: {r['content']}")
```

### Extract Source Information
```python
sources = [
    {
        "file": r["source_file"],
        "slide": r["slide_number"],
        "relevance": r["relevance_score"]
    }
    for r in results
]
```

### Filter Results by Score
```python
# Only high-confidence results
high_confidence = [r for r in results if r['relevance_score'] > 0.8]
```

---

## Advanced Operations

### Complex Question Answering
```python
answer = reasoning.answer_complex_question(
    "What is the treatment protocol for pediatric patients?"
)

print(f"Question: {answer['question']}")
print(f"Intent: {answer['intent']}")
print(f"Confidence: {answer['confidence']}")
print(f"Found in: {answer['total_documents_found']} documents")

for source in answer['sources']:
    print(f"  - {source['file']} (Slide {source['slide']})")
```

### Find Similar Documents
```python
# Search for similar items
comparison = reasoning.compare_documents(
    "Topic A",
    "Topic B"
)

print(f"Shared documents: {comparison['documents_in_both']}")
print(f"Only in A: {comparison['unique_to_topic1']}")
print(f"Only in B: {comparison['unique_to_topic2']}")
```

### Batch Process Queries
```python
queries = [
    "Demographics",
    "Treatment Options", 
    "Safety Data",
    "Outcomes",
    "Enrollment Criteria"
]

batch_results = reasoning.batch_search(queries, top_k=3)

# Process batch results
for result in batch_results:
    print(f"\nQuery: {result['query']}")
    print(f"Results: {result['result_count']}")
    for r in result['results'][:1]:  # Just top result
        print(f"  Top: {r['source_file']}")
```

---

## Statistics & Monitoring

### Get Search History
```python
history = agent.get_search_history()
for search in history[-5:]:  # Last 5 searches
    print(f"{search['timestamp']}: {search['query']} ({search['results_count']} results)")
```

### Library Statistics
```python
stats = agent.get_library_stats()
print(f"Vector DB path: {stats['vector_db_path']}")
print(f"Total searches: {stats['search_history_count']}")
```

### Full Statistics
```python
reasoning = PPTReasoningAgent(agent)
stats = reasoning.get_full_statistics()
print(f"Agent capabilities: {stats['capabilities']}")
```

### Clear History
```python
agent.clear_search_history()
```

---

## Integration Examples

### With FastAPI
```python
from fastapi import FastAPI
from backend.extraction import create_ppt_search_agent, PPTReasoningAgent

app = FastAPI()
agent = create_ppt_search_agent("Resources/PPTs/")
reasoning = PPTReasoningAgent(agent)

@app.post("/search")
async def search(query: str):
    return reasoning.search_with_reasoning(query)

@app.post("/answer")
async def answer(question: str):
    return reasoning.answer_complex_question(question)
```

### With Custom Class
```python
class PPTSearchService:
    def __init__(self):
        self.agent = create_ppt_search_agent("Resources/PPTs/")
        self.reasoning = PPTReasoningAgent(self.agent)
    
    def find_info(self, query):
        return self.reasoning.search_with_reasoning(query)
    
    def answer_q(self, question):
        return self.reasoning.answer_complex_question(question)

# Usage
service = PPTSearchService()
result = service.find_info("patient demographics")
```

### With Loops
```python
# Process multiple searches
queries = ["Topic A", "Topic B", "Topic C"]

for query in queries:
    results = agent.search(query, top_k=3)
    print(f"\n{query}:")
    for r in results:
        print(f"  - {r['source_file']}: {r['relevance_score']}")
```

---

## Common Patterns

### Find and Display
```python
def search_and_display(query, top_k=5):
    results = agent.search(query, top_k=top_k)
    for r in results:
        print(f"[{r['relevance_score']}] {r['source_file']} - {r['content'][:100]}")

search_and_display("disease mechanism")
```

### Get Top Result
```python
def get_best_match(query):
    results = agent.search(query, top_k=1)
    return results[0] if results else None

best = get_best_match("treatment")
if best:
    print(f"Best match: {best['source_file']}")
```

### Search Multiple Types
```python
def search_all_types(query):
    return {
        "text": agent.search_text_only(query),
        "tables": agent.search_tables_only(query),
        "images": agent.search_images_only(query),
        "notes": agent.search_notes_only(query)
    }

results = search_all_types("patient care")
for content_type, matches in results.items():
    print(f"{content_type}: {len(matches)} results")
```

---

## Full Workflow Example

```python
# COMPLETE EXAMPLE: Setup → Search → Answer → Report

# 1. Setup
from backend.extraction import create_ppt_search_agent, PPTReasoningAgent

print("Loading PPT library...")
agent = create_ppt_search_agent("Resources/PPTs/")
reasoning = PPTReasoningAgent(agent)

# 2. User queries
print("\n=== SEARCHES ===")
searches = agent.search("patient benefits", top_k=3)
print(f"Found {len(searches)} results")

# 3. Answer questions
print("\n=== Q&A ===")
answer = reasoning.answer_complex_question("What are the clinical outcomes?")
print(f"Confidence: {answer['confidence']}")
print(f"Sources: {len(answer['sources'])}")

# 4. Compare topics
print("\n=== COMPARISON ===")
comp = reasoning.compare_documents("benefits", "risks")
print(f"Documents in both: {len(comp['documents_in_both'])}")

# 5. Report
print("\n=== STATISTICS ===")
stats = agent.get_library_stats()
print(f"Total searches: {stats['search_history_count']}")
```

---

## Troubleshooting Commands

### Check if PPTs are loaded
```python
# Try a simple search
results = agent.search("test", top_k=1)
if results:
    print("✓ PPTs loaded successfully")
else:
    print("✗ No results - check PPT directory")
```

### See current search history
```python
history = agent.get_search_history()
print(f"Searches so far: {len(history)}")
for h in history[-3:]:
    print(f"  - {h['query']}")
```

### Test reasoning agent
```python
from backend.extraction import PPTReasoningAgent

reasoning = PPTReasoningAgent(agent)
intent = reasoning.parse_query_intent("Show me all tables")
print(f"Intent: {intent.intent_type}")
print(f"Content type: {intent.content_type}")
```

---

## Performance Tips

```python
# Tip 1: Reuse agent instance
agent = create_ppt_search_agent("Resources/PPTs/")  # Load once
results1 = agent.search("query1")  # Fast
results2 = agent.search("query2")  # Fast

# Tip 2: Increase top_k for first search
results = agent.search("query", top_k=20)  # Get more options
best = [r for r in results if r['relevance_score'] > 0.7]

# Tip 3: Use batch search for multiple queries
queries = ["Q1", "Q2", "Q3"]
all_results = reasoning.batch_search(queries, top_k=5)  # All at once

# Tip 4: Filter by type first to reduce results
text_only = agent.search_text_only("query")  # Filtered search
```

---

## Command Cheat Sheet

| Task | Command |
|------|---------|
| Load PPTs | `create_ppt_search_agent("path/")` |
| Simple search | `agent.search("query")` |
| Text only | `agent.search_text_only("query")` |
| Tables only | `agent.search_tables_only("query")` |
| Images only | `agent.search_images_only("query")` |
| Intelligent search | `reasoning.search_with_reasoning("query")` |
| Answer Q | `reasoning.answer_complex_question("Q")` |
| Compare | `reasoning.compare_documents("A", "B")` |
| Batch search | `reasoning.batch_search([Q1, Q2, Q3])` |
| Recommendations | `reasoning.get_document_recommendations("topic")` |
| History | `agent.get_search_history()` |
| Stats | `agent.get_library_stats()` |

---

**Ready to search your 100+ PPTs!** 🎉

Run `python examples/complete_search_guide.py` to see all examples in action.
