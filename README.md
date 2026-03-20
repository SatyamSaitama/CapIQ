# AgenticPPT - Agentic PowerPoint Processing

An intelligent system for extracting, processing, and managing PowerPoint presentations using AI agents and vector databases.

## 🎯 Overview

AgenticPPT combines advanced PowerPoint extraction with vector database integration to enable:
- 📊 **Content Extraction**: Extract all content from PPTX files (text, images, tables, notes)
- 📝 **Multiple Formats**: Save to JSON, Markdown, CSV, or plain text
- 🔍 **Vector Search**: Integrate with vector databases for semantic search and RAG
- 🤖 **Agentic Processing**: Leverage AI agents for intelligent content processing
- 📦 **Batch Processing**: Process multiple presentations efficiently

## 📁 Project Structure

```
AgenticPPT/
├── backend/
│   ├── extraction/          # PPT extraction module
│   │   ├── ppt_extractor.py     # Main extraction engine
│   │   ├── ppt_ingestion.py     # Vector DB integration
│   │   ├── cli.py               # Command-line interface
│   │   ├── README.md            # Detailed documentation
│   │   └── __init__.py
│   ├── ingestion/           # Vector database interface
│   │   ├── vector_db.py         # Chroma vector DB wrapper
│   │   └── __init__.py
│   └── __init__.py
├── examples/                # Usage examples
│   ├── ppt_extraction_examples.py
│   └── __init__.py
├── tests/                   # Unit tests
│   ├── test_ppt_extractor.py
│   └── __init__.py
├── Resources/
│   └── PPTs/               # Store your presentations here
├── output/                 # Extracted content output
├── requirements.txt         # Python dependencies
├── QUICKSTART.md           # Quick start guide
└── README.md               # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Extract a Presentation

**Using Command Line:**
```bash
python -m backend.extraction.cli Resources/PPTs/presentation.pptx -o output/
```

**Using Python:**
```python
from backend.extraction import extract_pptx, OutputFormat

content = extract_pptx(
    "Resources/PPTs/presentation.pptx",
    output_dir="output/",
    formats=[OutputFormat.JSON, OutputFormat.MARKDOWN]
)
```

### 3. View Results

```bash
cat output/presentation.json    # View JSON
cat output/presentation.markdown # View Markdown
```

---

## 📖 Complete Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in minutes
- **[backend/extraction/README.md](backend/extraction/README.md)** - Detailed extraction documentation
- **[examples/ppt_extraction_examples.py](examples/ppt_extraction_examples.py)** - Code examples

---

## 🎨 Features

### Extract Everything

- ✅ **Text Content** with formatting (bold, italic, colors, fonts)
- ✅ **Tables** in original structure
- ✅ **Images** with automatic extraction and saving
- ✅ **Speaker Notes** associated with slides
- ✅ **Metadata** (title, author, slide count, layout)

### Multiple Output Formats

| Format | Best For | Use Case |
|--------|----------|----------|
| **JSON** | Data processing | APIs, databases, programmatic access |
| **Markdown** | Reading & docs | Documentation, sharing, publishing |
| **CSV** | Analysis | Spreadsheets, data tools, databases |
| **Text** | Search & accessibility | Full-text search, terminal display |

### Vector Database Integration

```python
from backend.extraction import PPTToVectorDB
from backend.ingestion.vector_db import VectorDB

vector_db = VectorDB()
ingestion = PPTToVectorDB(vector_db)

# Ingest presentations
chunks = ingestion.ingest_pptx("presentation.pptx")

# Batch process directory
stats = ingestion.ingest_pptx_directory("Resources/PPTs/", recursive=True)
```

### Command-Line Interface

```bash
# Single file
python -m backend.extraction.cli input.pptx -o output/

# Multiple formats
python -m backend.extraction.cli input.pptx -f json markdown csv text

# Extract images
python -m backend.extraction.cli input.pptx --extract-images

# Batch process
python -m backend.extraction.cli Resources/PPTs/ --batch --recursive

# Display to console
python -m backend.extraction.cli input.pptx --display

# Verbose output
python -m backend.extraction.cli input.pptx -v
```

---

## 💻 Usage Examples

### Example 1: Simple Extraction

```python
from backend.extraction import extract_pptx

# Extract to JSON and Markdown
content = extract_pptx(
    "presentation.pptx",
    output_dir="output/",
)

print(f"Extracted {content.total_slides} slides")
```

### Example 2: Access Content Programmatically

```python
from backend.extraction import PPTExtractor

extractor = PPTExtractor()
content = extractor.extract("presentation.pptx")

for slide in content.slides:
    print(f"Slide {slide.slide_number}: {slide.title}")
    for text in slide.text_elements:
        print(f"  • {text.text}")
```

### Example 3: Extract and Ingest to Vector DB

```python
from backend.extraction import PPTToVectorDB
from backend.ingestion.vector_db import VectorDB

vector_db = VectorDB()
ingestion = PPTToVectorDB(vector_db)

# Single file
chunks = ingestion.ingest_pptx("presentation.pptx")

# Directory
stats = ingestion.ingest_pptx_directory(
    "Resources/PPTs/",
    metadata={"category": "training"}
)
```

### Example 4: Extract Images

```python
from backend.extraction import PPTExtractor

extractor = PPTExtractor(output_dir="images/")
content = extractor.extract("presentation.pptx")

# Images automatically saved to images/ directory
for slide in content.slides:
    for img in slide.images:
        print(f"Extracted: {img.filename}")
```

---

## 🧪 Testing

Run test suite:

```bash
python -m pytest tests/

# With coverage
python -m pytest tests/ --cov=backend/extraction
```

---

## 📊 Data Structures

### PresentationContent

```python
{
    "filename": str,           # e.g., "presentation.pptx"
    "title": str,             # e.g., "Annual Report"
    "author": str,            # e.g., "John Doe"
    "total_slides": int,      # e.g., 24
    "slides": [SlideContent]  # List of slides
}
```

### SlideContent

```python
{
    "slide_number": int,              # 1-indexed
    "title": str,                     # Slide title
    "text_elements": [TextContent],   # Extracted text
    "tables": [Table],                # Tabular data
    "images": [SlideImage],           # Image metadata
    "notes": str,                     # Speaker notes
    "layout_name": str                # Slide layout type
}
```

### TextContent

```python
{
    "text": str,           # Actual text content
    "font_size": int,      # Font size in points
    "bold": bool,          # Bold formatting
    "italic": bool,        # Italic formatting
    "color": str           # Color hex value
}
```

---

## 🔧 Advanced Usage

### Custom Metadata During Ingestion

```python
ingestion = PPTToVectorDB(vector_db)

stats = ingestion.ingest_pptx_directory(
    "Resources/PPTs/",
    metadata={
        "department": "Training",
        "year": 2024,
        "confidential": False
    }
)
```

### Batch Processing with Progress

```python
from pathlib import Path
from backend.extraction import extract_pptx

for pptx_file in Path("Resources/PPTs/").glob("*.pptx"):
    try:
        content = extract_pptx(
            str(pptx_file),
            output_dir="output/",
        )
        print(f"✓ {pptx_file.name}: {content.total_slides} slides")
    except Exception as e:
        print(f"✗ {pptx_file.name}: {e}")
```

### Export to Specific Format

```python
from backend.extraction import PPTExtractor, OutputFormat

extractor = PPTExtractor()
content = extractor.extract("presentation.pptx")

# Save to single format
extractor.save_markdown(content, "output.md")

# Or use generic save method
extractor.save(content, "output.csv", OutputFormat.CSV)
```

---

## 🐛 Troubleshooting

### Issue: "No module named 'pptx'"
**Solution:** Install python-pptx
```bash
pip install python-pptx
```

### Issue: Memory issues with large files
**Solution:** Process incrementally or disable image extraction
```python
extractor = PPTExtractor(output_dir=None)  # No image extraction
```

### Issue: Slow extraction
**Solution:** Extract to SSD, use batch processing, or disable unused features

---

## 📋 Requirements

- Python 3.8+
- python-pptx >= 0.6.21
- langchain >= 0.1.0
- chromadb >= 0.4.0 (for vector DB features)

See [requirements.txt](requirements.txt) for complete list.

---

## 🤝 Contributing

Areas for enhancement:
- [ ] Support for PPTM (macro-enabled) files
- [ ] OCR for text in images
- [ ] Animation extraction
- [ ] Hyperlink preservation
- [ ] Theme and design metadata

---

## 📝 License

[Add your license here]

---

## 📞 Support

For issues or questions:
1. Check [QUICKSTART.md](QUICKSTART.md)
2. Review [backend/extraction/README.md](backend/extraction/README.md)
3. See [examples/ppt_extraction_examples.py](examples/ppt_extraction_examples.py)
4. Check error logs with verbose flag: `-v` or `--verbose`

---

## 🎓 Learning Resources

- **[python-pptx Documentation](https://python-pptx.readthedocs.io/)**
- **[LangChain Documentation](https://python.langchain.com/)**
- **[Chroma Vector DB](https://www.trychroma.com/)**

---

Made with ❤️ for intelligent presentation processing
