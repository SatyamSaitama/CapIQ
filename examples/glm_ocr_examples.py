"""
GLM-OCR Integration Examples

Complete working examples showing how to use GLM-OCR with your PPT extraction system.
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# EXAMPLE 1: Simple Single Image OCR
# ============================================================================

def example_1_simple_ocr():
    """Extract text from a single image using GLM-OCR"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Simple Single Image OCR")
    print("="*70)
    
    from backend.extraction.glm_ocr_integration import create_ocr_processor
    
    # Create processor (try transformers first, falls back if needed)
    print("\n[1/2] Creating OCR processor...")
    processor = create_ocr_processor(backend="transformers")
    
    if not processor._backend_ready:
        print("⚠ Transformers backend not ready. Install with:")
        print("  pip install transformers torch pillow")
        print("\nOr use Ollama backend instead:")
        print("  processor = create_ocr_processor(backend='ollama')")
        return
    
    # Example: You would have actual image files
    print("\n[2/2] Extracting text from image...")
    print("  (Replace 'test_image.png' with your actual image)")
    
    try:
        result = processor.extract_text("test_image.png", task_type="text")
        
        print(f"\n✓ Extraction successful!")
        print(f"  Text: {result.text[:100]}...")
        print(f"  Confidence: {result.confidence:.2%}")
        print(f"  Processing time: {result.processing_time_ms:.0f}ms")
        
    except FileNotFoundError:
        print(f"\n⚠ Image not found: test_image.png")
        print("  This is just a demo. Use with real image files.")
    except Exception as e:
        print(f"\n✗ Error: {e}")


# ============================================================================
# EXAMPLE 2: Image Enhancement
# ============================================================================

def example_2_image_enhancement():
    """Enhance image with OCR text extraction"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Image Enhancement with OCR")
    print("="*70)
    
    from backend.extraction.glm_ocr_integration import create_image_enhancer
    
    print("\n[1/3] Creating image enhancer...")
    enhancer = create_image_enhancer(backend="transformers", enable_ocr=True)
    
    print("[2/3] Setting up demo...")
    original_text = "Chart showing patient data"
    image_path = "chart.png"
    
    print(f"  Original text: {original_text}")
    print(f"  Image: {image_path}")
    
    print("\n[3/3] Enhancing image with OCR...")
    try:
        enhanced_text, metadata = enhancer.enhance_image(
            image_path,
            original_text=original_text
        )
        
        print(f"\n✓ Enhancement successful!")
        print(f"  Enhanced text:\n    {enhanced_text[:200]}...")
        print(f"\n  Metadata:")
        print(f"    Confidence: {metadata.confidence:.2%}")
        print(f"    Processing time: {metadata.processing_ms:.0f}ms")
        
    except FileNotFoundError:
        print(f"\n⚠ Image not found: {image_path}")
        print("  Demo purposes only.")
    except Exception as e:
        print(f"\n✗ Error: {e}")


# ============================================================================
# EXAMPLE 3: Batch OCR Processing
# ============================================================================

def example_3_batch_ocr():
    """Process multiple images in batch"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Batch OCR Processing")
    print("="*70)
    
    from backend.extraction.glm_ocr_integration import create_ocr_processor
    
    print("\n[1/2] Creating OCR processor...")
    processor = create_ocr_processor(backend="ollama")  # Ollama is faster for batch
    
    print("[2/2] Setting up batch processing...")
    
    # Example image paths
    image_files = [
        "slide1_image1.png",
        "slide1_image2.png",
        "slide2_image1.png",
        "slide2_image2.png",
        "slide3_image1.png",
    ]
    
    print(f"\n📊 Processing {len(image_files)} images...")
    
    # Filter to existing files
    existing_files = [f for f in image_files if os.path.exists(f)]
    
    if not existing_files:
        print("⚠ No image files found. Demo setup:")
        print(f"  Would process: {', '.join(image_files[:2])}...")
        return
    
    try:
        results = processor.extract_text_batch(existing_files)
        
        print(f"\n✓ Batch processing complete!")
        for path, result in zip(existing_files, results):
            print(f"\n  📄 {path}")
            print(f"     Text: {result.text[:50]}...")
            print(f"     Confidence: {result.confidence:.2%}")
            print(f"     Time: {result.processing_time_ms:.0f}ms")
        
        # Summary
        avg_time = sum(r.processing_time_ms for r in results) / len(results)
        print(f"\n  Average processing time: {avg_time:.0f}ms per image")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


# ============================================================================
# EXAMPLE 4: Integration with PPT Extractor
# ============================================================================

def example_4_ppt_integration():
    """Integrate GLM-OCR with PPT extraction"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Integration with PPT Extractor")
    print("="*70)
    
    print("""
This example shows how to integrate GLM-OCR with your PPT extractor.

Option A - Enable OCR during extraction:
───────────────────────────────────────
    from backend.extraction import PPTExtractor
    
    # Extract with OCR enabled
    extractor = PPTExtractor(enable_ocr=True, ocr_backend="ollama")
    content = extractor.extract("presentation.pptx")
    
    # Images now have OCR text!
    for slide in content.slides:
        for image in slide.images:
            print(f"Image text: {image.text}")


Option B - Post-process with OCR:
─────────────────────────────────
    from backend.extraction import PPTExtractor
    from backend.extraction.glm_ocr_integration import create_image_enhancer
    
    # Extract normally first
    extractor = PPTExtractor()
    content = extractor.extract("presentation.pptx")
    
    # Then enhance images with OCR
    enhancer = create_image_enhancer(backend="ollama")
    
    for slide in content.slides:
        for image in slide.images:
            enhanced, meta = enhancer.enhance_image(image.path)
            image.text = enhanced
            print(f"✓ Enhanced: {image.path}")


Option C - Use in CLI:
─────────────────────
    # Extract with OCR enabled
    python -m backend.extraction.cli Resources/PPTs/ \\
        -o output/ \\
        --enable-ocr \\
        --ocr-backend ollama
    """)
    
    print("\n(See GLM_OCR_INTEGRATION_GUIDE.md for complete integration details)")


# ============================================================================
# EXAMPLE 5: OCR + Search Agent Integration
# ============================================================================

def example_5_search_with_ocr():
    """Use OCR-enhanced PPTs with search agent"""
    print("\n" + "="*70)
    print("EXAMPLE 5: OCR-Enhanced Search Agent")
    print("="*70)
    
    print("""
This example shows how OCR improves your search agent.

Without OCR:
────────────
    agent = create_ppt_search_agent("Resources/PPTs/")
    
    # Search finds text ONLY from direct slide content
    results = agent.search("patient age in chart")
    # Won't find age data if it's only shown in a slide image!


With OCR:
─────────
    # Pre-process PPTs with OCR
    from backend.extraction import PPTExtractor
    from backend.extraction.glm_ocr_integration import create_image_enhancer
    
    extractor = PPTExtractor(enable_ocr=True, ocr_backend="ollama")
    
    for ppt_file in Path("Resources/PPTs/").glob("*.pptx"):
        content = extractor.extract(str(ppt_file))
        # Re-save or re-index with OCR text included
    
    # Now create search agent
    agent = create_ppt_search_agent("Resources/PPTs/")
    
    # Search NOW finds text in images!
    results = agent.search("patient age in chart", top_k=10)
    
    for r in results:
        print(f"Found in: {r['source_file']}")
        print(f"  Content: {r['content'][:100]}...")
        print(f"  Score: {r['relevance_score']:.2%}")


Benefits:
─────────
✅ Find text in diagrams, charts, screenshots
✅ Improved search relevance
✅ Better document understanding
✅ Supports complex visuals
    """)


# ============================================================================
# EXAMPLE 6: Different Backends Comparison
# ============================================================================

def example_6_backends_comparison():
    """Compare different OCR backends"""
    print("\n" + "="*70)
    print("EXAMPLE 6: OCR Backends Comparison")
    print("="*70)
    
    print("""
Different backends for different use cases:

┌─────────────┬──────────┬────────┬──────────────┬──────────────┐
│ Backend     │ Speed    │ Memory │ Setup        │ Best For     │
├─────────────┼──────────┼────────┼──────────────┼──────────────┤
│ Transformers│ Slow     │ 4GB+   │ Easy (pip)   │ Getting started
│ vLLM        │ Fast ⚡  │ 8GB+   │ Container    │ High throughput
│ SGLang      │ Very Fast│ 6GB+   │ Container    │ Production
│ Ollama      │ Medium   │ 3GB+   │ Easy         │ Local/Mac
└─────────────┴──────────┴────────┴──────────────┴──────────────┘

Quick Start (Pick One):
───────────────────────

1️⃣ Easiest - Ollama:
   # Install: https://ollama.ai
   # Run: ollama serve (in another terminal)
   processor = create_ocr_processor(backend="ollama")

2️⃣ Fast - vLLM in Docker:
   # docker pull vllm/vllm-openai:nightly
   # docker run -p 8080:8080 vllm/vllm-openai:nightly serve zai-org/GLM-OCR
   processor = create_ocr_processor(backend="vllm")

3️⃣ Local - Transformers:
   # pip install transformers torch
   processor = create_ocr_processor(backend="transformers")

Performance Benchmarks (per image):
───────────────────────────────────
Transformers (CPU):  2-5 seconds ⏱️
Transformers (GPU):  0.5-1 second
vLLM:               0.2-0.5 second ⚡
SGLang:             0.1-0.3 second ⚡⚡
Ollama:             1-3 seconds
    """)


# ============================================================================
# EXAMPLE 7: Production Workflow
# ============================================================================

def example_7_production_workflow():
    """Complete production workflow"""
    print("\n" + "="*70)
    print("EXAMPLE 7: Production Workflow")
    print("="*70)
    
    print("""
Complete workflow for production deployment:

Step 1: Prepare Environment
──────────────────────────
    # Install dependencies
    pip install transformers torch pillow ollama-python
    
    # Or use ready-made backend
    docker pull vllm/vllm-openai:nightly


Step 2: Configure OCR
────────────────────
    import os
    os.environ['GLM_OCR_BACKEND'] = 'ollama'  # or 'vllm'
    os.environ['GLM_OCR_MAX_CONCURRENT'] = '4'


Step 3: Batch Process PPTs
──────────────────────────
    from backend.extraction import PPTExtractor
    from pathlib import Path
    
    extractor = PPTExtractor(
        enable_ocr=True,
        ocr_backend='ollama'
    )
    
    for ppt_path in Path('Resources/PPTs/').glob('*.pptx'):
        print(f'Processing: {ppt_path.name}')
        content = extractor.extract(str(ppt_path))
        
        # Save with metadata
        output_path = f'output/{ppt_path.stem}_with_ocr.json'
        save_extraction(content, output_path)


Step 4: Build Search Index
──────────────────────────
    from backend.extraction import create_ppt_search_agent
    
    # Create search agent (uses all PPTs)
    agent = create_ppt_search_agent('Resources/PPTs/')
    
    # Returns indexing stats
    stats = agent.ingest_ppt_library('Resources/PPTs/')
    print(f'Indexed: {stats["total_documents"]} docs')


Step 5: Deploy Search API
─────────────────────────
    from fastapi import FastAPI
    
    app = FastAPI()
    agent = create_ppt_search_agent('Resources/PPTs/')
    
    @app.post("/search")
    async def search(query: str, top_k: int = 10):
        results = agent.search(query, top_k=top_k)
        return { "results": results }
    
    # Run: uvicorn app:app --port 8000


Step 6: Monitor & Maintain
──────────────────────────
    # Check search quality
    test_queries = [
        "What are the patient demographics?",
        "Show clinical benefits",
        "Find safety data in charts"
    ]
    
    for q in test_queries:
        results = agent.search(q, top_k=1)
        print(f"Query: {q}")
        print(f"  Found: {results[0]['source_file']}")
        print(f"  Score: {results[0]['relevance_score']:.2%}")


Performance Targets:
────────────────────
✓ Indexing: < 30 min for 100 PPTs
✓ Search: < 500ms per query
✓ Accuracy: > 80% relevant results
✓ Memory: < 2 GB for search service
    """)


# ============================================================================
# EXAMPLE 8: Troubleshooting & Tips
# ============================================================================

def example_8_troubleshooting():
    """Troubleshooting guide and tips"""
    print("\n" + "="*70)
    print("EXAMPLE 8: Troubleshooting & Performance Tips")
    print("="*70)
    
    print("""
Common Issues & Solutions:
──────────────────────────

❌ "ModuleNotFoundError: No module named 'transformers'"
✅ Fix: pip install transformers torch
   Alternative: Use Ollama backend instead

❌ "vLLM server not responding"
✅ Fix: Start vLLM server first:
   vllm serve zai-org/GLM-OCR --port 8080

❌ "Ollama not found"
✅ Fix: 1. Install from https://ollama.ai
        2. ollama pull glm-ocr
        3. Keep ollama serve running

❌ Out of Memory (OOM)
✅ Fixes:
   - Use Ollama (lower memory)
   - Reduce batch size: max_concurrent=2
   - Process in smaller chunks
   - Use CPU instead of GPU
   
❌ Very slow processing
✅ Fixes:
   - Switch to faster backend (vLLM > SGLang > Ollama)
   - Enable GPU acceleration
   - Optimize image resolution
   - Use async batch processing


Performance Tips:
─────────────────

1. Use Async Processing
   ────────────────────
   # Instead of:
   for img in images:
       result = processor.extract_text(img)
   
   # Do:
   results = asyncio.run(
       processor.extract_text_async(images, max_concurrent=4)
   )


2. Right-Size Images
   ─────────────────
   # Large images slow down OCR
   from PIL import Image
   img = Image.open('large.png')
   img.thumbnail((1024, 1024))  # Max 1024x1024
   img.save('resized.png')


3. Task-Specific Prompts
   ────────────────────
   # For tables only:
   result = processor.extract_text(img, task_type='table')
   
   # For formulas only:
   result = processor.extract_text(img, task_type='formula')
   
   # For everything:
   result = processor.extract_text(img, task_type='mixed')


4. Confidence Filtering
   ───────────────────
   results = processor.extract_text_batch(images)
   
   # Filter by confidence
   high_confidence = [r for r in results if r.confidence > 0.8]


5. Monitor Progress
   ────────────────
   from tqdm import tqdm
   
   for img in tqdm(images, desc="OCR Processing"):
       result = processor.extract_text(img)


Monitoring Checklist:
────────────────────
□ Track OCR processing times
□ Monitor memory usage
□ Check confidence scores
□ Validate extracted text
□ Test search quality
□ Review error rates

Optimization Checklist:
──────────────────────
□ Chose right backend for use case
□ Enabled async processing
□ Set optimal batch size
□ Optimized image resolution
□ Added error handling
□ Implemented caching
□ Monitor resource usage
    """)


# ============================================================================
# Main Demo Selector
# ============================================================================

def main():
    """Run all examples"""
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║          GLM-OCR Integration Examples for PPT Extraction           ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
""")
    
    examples = [
        ("1", "Simple Single Image OCR", example_1_simple_ocr),
        ("2", "Image Enhancement with OCR", example_2_image_enhancement),
        ("3", "Batch OCR Processing", example_3_batch_ocr),
        ("4", "PPT Extractor Integration", example_4_ppt_integration),
        ("5", "OCR + Search Agent", example_5_search_with_ocr),
        ("6", "Backend Comparison", example_6_backends_comparison),
        ("7", "Production Workflow", example_7_production_workflow),
        ("8", "Troubleshooting & Tips", example_8_troubleshooting),
        ("all", "Run All Examples", None),
    ]
    
    print("\nAvailable Examples:")
    for num, title, _ in examples:
        print(f"  {num}: {title}")
    
    print("\nRunning all examples...\n")
    
    # Run all examples
    for num, title, func in examples[:-1]:
        try:
            func()
        except Exception as e:
            print(f"\n✗ Error in {title}: {e}")
            logger.exception(f"Error in example {num}")
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print("""
✅ Examples completed!

Next Steps:
───────────
1. Choose an OCR backend (Ollama recommended for starting)
2. Install dependencies
3. Try Example 1 with your own image
4. Integrate with PPT extractor (Example 4)
5. Use with search agent (Example 5)

Resources:
──────────
📖 Full guide: GLM_OCR_INTEGRATION_GUIDE.md
💻 Source code: backend/extraction/glm_ocr_integration.py
🔍 Search guide: SEARCH_QUICK_REFERENCE.md

Need Help?
──────────
See GLM_OCR_INTEGRATION_GUIDE.md for:
- Installation instructions
- Backend-specific setup
- Integration examples
- Troubleshooting
- Performance optimization

Happy OCR-ing! 🚀
""")


if __name__ == "__main__":
    main()
