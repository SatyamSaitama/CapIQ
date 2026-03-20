# PPT Extractor - Quick Reference Guide

## 🚀 Installation (2 minutes)

```bash
# Navigate to project
cd c:\Users\SatyamKumar\Projects\AgenticPPT

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "from backend.extraction import PPTExtractor; print('✓ Ready!')"
```

## 📖 Documentation Files

| File | Purpose | Read Time |
|------|---------|-----------|
| **QUICKSTART.md** | Get started in minutes | 5 min |
| **README.md** | Project overview | 10 min |
| **DEPLOYMENT.md** | Installation & troubleshooting | 15 min |
| **ARCHITECTURE.md** | System design & internals | 20 min |
| **IMPLEMENTATION_SUMMARY.md** | What was built | 10 min |

## 💻 Common Commands

### CLI Commands

```bash
# Extract single file to JSON + Markdown
python -m backend.extraction.cli presentation.pptx -o output/

# Extract to all formats
python -m backend.extraction.cli presentation.pptx -f json markdown csv text -o output/

# Extract with images
python -m backend.extraction.cli presentation.pptx --extract-images -o output/

# Display to console
python -m backend.extraction.cli presentation.pptx --display

# Batch process directory
python -m backend.extraction.cli Resources/PPTs/ --batch -o output/

# Batch recursive with verbose output
python -m backend.extraction.cli Resources/PPTs/ --batch --recursive -v -o output/

# Show help
python -m backend.extraction.cli --help
```

### Python API Quick Start

```python
# Import
from backend.extraction import extract_pptx, PPTExtractor, OutputFormat

# One-liner extraction
content = extract_pptx("file.pptx", "output/")

# Detailed control
extractor = PPTExtractor()
content = extractor.extract("file.pptx")
extractor.save_json(content, "output.json")
extractor.save_markdown(content, "output.md")

# Vector DB integration
from backend.extraction import PPTToVectorDB
from backend.ingestion.vector_db import VectorDB

ingestion = PPTToVectorDB(VectorDB())
chunks = ingestion.ingest_pptx("file.pptx")
```

## 📁 Important Directories

```
Resources/PPTs/          → Place your PPTX files here
output/                  → Extracted content goes here
backend/extraction/      → Core extraction modules
examples/                → Working code examples
tests/                   → Unit tests
```

## ✅ Setup Checklist

- [ ] Python 3.8+ installed: `python --version`
- [ ] pip available: `pip --version`
- [ ] Project location: `cd c:\Users\SatyamKumar\Projects\AgenticPPT`
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Test import: `python -c "from backend.extraction import PPTExtractor"`
- [ ] Create Resources/PPTs: `mkdir Resources/PPTs`
- [ ] Add sample PPTX file to Resources/PPTs/
- [ ] Test extraction: `python -m backend.extraction.cli Resources/PPTs/sample.pptx -o output/`
- [ ] Verify output: Check output directory for generated files

## 🎯 First Steps

### Step 1: Install (1 min)
```bash
pip install -r requirements.txt
```

### Step 2: Verify (1 min)
```bash
python -m backend.extraction.cli --help
```

### Step 3: Extract (2 min)
```bash
# Copy your PPTX to Resources/PPTs/
# Then run:
python -m backend.extraction.cli Resources/PPTs/your_file.pptx -o output/
```

### Step 4: Check Results (30 sec)
```bash
# View generated files
ls -la output/
```

## 🔍 Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| `No module named 'pptx'` | `pip install python-pptx` |
| `File not found` | Check file path exists |
| `Permission denied` | Ensure output dir is writable |
| `Out of memory` | Disable images: `output_dir=None` |
| `Module not found` | Run from project root directory |

## 📊 Key Classes & Methods

### PPTExtractor
```python
extractor = PPTExtractor(output_dir="path/")
content = extractor.extract("file.pptx")        # Main method
extractor.save_json(content, "out.json")        # Save as JSON
extractor.save_markdown(content, "out.md")      # Save as Markdown
extractor.save_csv(content, "out.csv")          # Save as CSV
```

### PPTToVectorDB
```python
ingestion = PPTToVectorDB(vector_db)
chunks = ingestion.ingest_pptx("file.pptx")                    # Ingest single
stats = ingestion.ingest_pptx_directory("dir/", recursive=True) # Batch
```

### Convenience Function
```python
from backend.extraction import extract_pptx
content = extract_pptx("file.pptx", "output/")  # All-in-one
```

## 📈 Expected Output

After running extraction:

```
output/
├── presentation.json          ← Structured data
├── presentation.markdown      ← Readable format
├── presentation.csv          ← Tabular format
├── presentation.text         ← Plain text
└── images/                   ← Extracted images (if --extract-images)
    ├── slide_001_image1.png
    ├── slide_002_image1.jpg
    └── slide_003_image1.png
```

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=backend/extraction

# Run specific test
python -m pytest tests/test_ppt_extractor.py::TestPPTExtractor::test_extractor_initialization
```

## 📚 Examples

See 6 complete working examples in `examples/ppt_extraction_examples.py`:

1. Basic extraction to JSON
2. Multiple format extraction
3. Programmatic content access
4. Batch directory processing
5. Image extraction
6. Vector database integration

```bash
# Run examples
python examples/ppt_extraction_examples.py
```

## 🔗 Integration Points

### With Vector DB
```python
from backend.extraction import PPTToVectorDB
ingestion = PPTToVectorDB(your_vector_db)
ingestion.ingest_pptx("presentation.pptx")
```

### With AI Agents
```python
from backend.extraction import extract_pptx
content = extract_pptx("presentation.pptx")
# Pass content to your AI agent for analysis
```

### With Web Framework
```python
from backend.extraction import PPTExtractor

def extract_endpoint(file_path):
    extractor = PPTExtractor()
    return extractor.extract(file_path)
```

## 💡 Tips & Tricks

1. **Fast extraction**: Use JSON format (default)
2. **Readable output**: Use Markdown format
3. **Analysis**: Use CSV format
4. **Search**: Index JSON with vector DB
5. **Batch process**: Use CLI with `--batch --recursive`
6. **Debug**: Use `-v` or `--verbose` flag
7. **Display**: Use `--display` to preview

## 🎓 Learning Path

**5 minutes**: QUICKSTART.md  
**15 minutes**: Try CLI examples  
**30 minutes**: Run Python examples  
**1 hour**: Read ARCHITECTURE.md  
**2 hours**: Integrate with your system  

## 📞 Quick Support

| Need | File |
|------|------|
| How to install | DEPLOYMENT.md |
| How to use | QUICKSTART.md |
| Full details | README.md |
| Code examples | examples/ppt_extraction_examples.py |
| API reference | backend/extraction/README.md |
| Architecture | ARCHITECTURE.md |

## 🌟 Key Features

✅ Extract text with formatting  
✅ Extract tables  
✅ Extract images  
✅ Extract speaker notes  
✅ Save as JSON/Markdown/CSV/Text  
✅ Vector DB integration  
✅ Batch processing  
✅ CLI and Python API  

---

**Ready?** Place a PPTX in `Resources/PPTs/` and run:
```bash
python -m backend.extraction.cli Resources/PPTs/presentation.pptx -o output/
```

**Need help?** Open the corresponding documentation file above.
