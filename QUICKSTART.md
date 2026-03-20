# PPT Extractor - Quick Start Guide

## Installation

### 1. Install Dependencies

```bash
# Install python-pptx (main dependency)
pip install python-pptx

# Or install all project dependencies
pip install -r requirements.txt
```

### 2. Verify Installation

```python
from backend.extraction import PPTExtractor
print("✓ PPT Extractor ready!")
```

---

## Basic Usage

### Option 1: Extract Single File (Programmatic)

```python
from backend.extraction import extract_pptx, OutputFormat
from pathlib import Path

# Extract presentation
content = extract_pptx(
    pptx_path="Resources/PPTs/my_presentation.pptx",
    output_dir="output/extracted",
    formats=[OutputFormat.JSON, OutputFormat.MARKDOWN]
)

print(f"✓ Extracted {content.total_slides} slides")
```

### Option 2: Command Line Interface

```bash
# Extract single file
python -m backend.extraction.cli Resources/PPTs/presentation.pptx -o output/

# Extract to multiple formats
python -m backend.extraction.cli presentation.pptx -o output/ -f json markdown csv text

# Extract with images
python -m backend.extraction.cli presentation.pptx -o output/ --extract-images

# Display to console
python -m backend.extraction.cli presentation.pptx --display

# Batch process directory
python -m backend.extraction.cli Resources/PPTs/ -o output/ --batch --recursive
```

---

## Common Tasks

### Extract and Save to JSON

```python
from backend.extraction import PPTExtractor

extractor = PPTExtractor()
content = extractor.extract("presentation.pptx")
extractor.save_json(content, "output.json")
```

### Extract and Save to Markdown

```python
from backend.extraction import PPTExtractor

extractor = PPTExtractor()
content = extractor.extract("presentation.pptx")
extractor.save_markdown(content, "output.md")
```

### Extract Images

```python
from backend.extraction import PPTExtractor

# Initialize with output directory for images
extractor = PPTExtractor(output_dir="extracted_images/")
content = extractor.extract("presentation.pptx")

# Images are automatically saved
print(f"Total images: {sum(len(s.images) for s in content.slides)}")
```

### Process Multiple Files

```python
from backend.extraction import extract_pptx
from pathlib import Path

# Process all PPTX files in directory
for pptx_file in Path("Resources/PPTs/").glob("*.pptx"):
    content = extract_pptx(
        str(pptx_file),
        output_dir="output/",
    )
    print(f"✓ Processed {pptx_file.name}")
```

### Access Extracted Data Programmatically

```python
from backend.extraction import PPTExtractor

extractor = PPTExtractor()
content = extractor.extract("presentation.pptx")

# Presentation metadata
print(f"Title: {content.title}")
print(f"Author: {content.author}")

# Iterate slides
for slide in content.slides:
    print(f"\nSlide {slide.slide_number}: {slide.title}")
    
    # Text content
    for text in slide.text_elements:
        print(f"  Text: {text.text}")
        print(f"    Bold: {text.bold}, Italic: {text.italic}")
    
    # Tables
    for table in slide.tables:
        print(f"  Table with {len(table)} rows")
    
    # Images
    for img in slide.images:
        print(f"  Image: {img.filename}")
    
    # Notes
    if slide.notes:
        print(f"  Notes: {slide.notes}")
```

### Vector Database Integration

```python
from backend.extraction import PPTToVectorDB
from backend.ingestion.vector_db import VectorDB

# Initialize vector database
vector_db = VectorDB()

# Create ingestion interface
ingestion = PPTToVectorDB(vector_db)

# Ingest single file
chunks = ingestion.ingest_pptx("presentation.pptx")
print(f"✓ Ingested {chunks} chunks")

# Batch ingest directory
stats = ingestion.ingest_pptx_directory(
    "Resources/PPTs/",
    recursive=True,
    metadata={"category": "training"}
)

print(f"Files: {stats['files_processed']}")
print(f"Chunks: {stats['total_chunks']}")
print(f"Errors: {stats['files_failed']}")
```

---

## Output Formats

### JSON
Complete structured data - best for programmatic processing.
```json
{
  "filename": "presentation.pptx",
  "title": "My Presentation",
  "author": "John Doe",
  "total_slides": 10,
  "slides": [...]
}
```

### Markdown
Formatted text - best for reading, documentation, and sharing.
```markdown
# My Presentation
**Author:** John Doe

---

## Slide 1
### Title
- Bullet point 1
- Bullet point 2
```

### CSV
Tabular format - best for analysis and data tools.
```
Slide Number,Title,Content Type,Content,Notes
1,Introduction,Text,"Welcome to the presentation",
```

### Text
Plain text - best for search and accessibility.

---

## Examples

See [ppt_extraction_examples.py](../examples/ppt_extraction_examples.py) for more examples:

1. Basic extraction to JSON
2. Multiple format extraction  
3. Programmatic content access
4. Batch directory processing
5. Image extraction
6. Vector database integration

Run examples:
```bash
cd c:\Users\SatyamKumar\Projects\AgenticPPT
python examples/ppt_extraction_examples.py
```

---

## Troubleshooting

### Error: "No module named 'pptx'"
**Solution**: Install python-pptx
```bash
pip install python-pptx
```

### Error: "File not found"
**Solution**: Use absolute path or ensure file exists
```python
from pathlib import Path
file_path = Path("Resources/PPTs/presentation.pptx")
if file_path.exists():
    content = extract_pptx(str(file_path))
```

### Large files taking too long
**Solution**: Process contents as you extract instead of waiting
```python
from backend.extraction import PPTExtractor

extractor = PPTExtractor()
content = extractor.extract("large_presentation.pptx")

# Process slides as you iterate
for slide in content.slides:
    # Process slide immediately
    process_slide(slide)
```

### Memory issues with many images
**Solution**: Disable image extraction if not needed
```python
extractor = PPTExtractor(output_dir=None)  # No image extraction
```

---

## Performance Tips

1. **For large batches**: Process files individually rather than loading all at once
2. **For many images**: Extract to SSD for faster I/O
3. **For searching**: Use JSON format with vector DB for full-text search
4. **For display**: Use Markdown format for better readability

---

## Next Steps

1. ✅ Install dependencies
2. ✅ Try basic extraction
3. ✅ Run examples
4. ✅ Integrate with your pipeline
5. ✅ Set up vector DB integration

For more details, see:
- [PPT Extractor Documentation](backend/extraction/README.md)
- [Examples](examples/ppt_extraction_examples.py)
- [Tests](tests/test_ppt_extractor.py)
