# PPT Extractor - Architecture & Design

## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        USER INTERFACE LAYER                  │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─── CLI Tool ────┐    ┌─── Python API ────┐               │
│  │ cli.py          │    │ ppt_extractor.py   │               │
│  │ argparse        │    │ extract_pptx()     │               │
│  │ batch support   │    │ PPTExtractor()     │               │
│  └─────────────────┘    └────────────────────┘               │
│                                                               │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    EXTRACTION ENGINE LAYER                    │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│              ┌─── PPTExtractor (Core Engine) ───┐            │
│              │                                  │            │
│              │ Methods:                         │            │
│              │ • extract()      - Main entry    │            │
│              │ • _extract_slide() - Slide proc  │            │
│              │ • _extract_text_content()        │            │
│              │ • _extract_table()               │            │
│              │ • _extract_image()               │            │
│              │                                  │            │
│              └──────────────────────────────────┘            │
│                                                               │
└──────────────────────────────────────────────────────────────┘
                           │
                ┌──────────┼──────────┐
                │          │          │
                ▼          ▼          ▼
        ┌────────────┐ ┌────────┐ ┌─────────┐
        │ Text       │ │ Tables │ │ Images  │
        │ Extraction │ │Extract │ │Extract  │
        │ (with fmt) │ │(rows)  │ │(save)   │
        └────────────┘ └────────┘ └─────────┘
                │
                ▼
        ┌──────────────────────┐
        │  PresentationContent │
        │  (Data Model)        │
        │                      │   
        │  • filename          │
        │  • title             │
        │  • author            │
        │  • slides[] ────────┐│
        │  • total_slides     ││
        └──────────────────────┘│
                                │
                ┌───────────────┘
                ▼
┌──────────────────────────────────────────────────────────────┐
│                      OUTPUT FORMAT LAYER                      │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  JSON        Markdown        CSV          Plain Text         │
│  ───         ────────        ───          ──────────         │
│  • Full      • Readable      • Tabular    • SearchApp        │
│    structure • Formatted     • Analysis   • Terminal         │
│  • Machine   • Shareable     • Tools      • Accessible       │
│    readable                  • Reports                       │
│                                                               │
└──────────────────────────────────────────────────────────────┘
                           │
                ┌──────────┼──────────┐
                │          │          │
                ▼          ▼          ▼
            Output/    Output/    Output/
            *.json     *.md       *.csv
```

## Data Flow Diagram

```
┌─────────────────────┐
│  Input PPTX File    │
│  (presentation.pptx)│
└──────────┬──────────┘
           │
           ▼
      ┌─────────┐
      │ Extract │  Uses python-pptx library
      │ Content │  to parse PPTX structure
      └────┬────┘
           │
    ┌──────┼──────┐
    │      │      │
    ▼      ▼      ▼
 Slides  ─Text─  Table
         ─────   ─────
         Images  Notes
         ──────  ─────
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
 Format     Store
 Output     to Disk
 ────────   ──────────
 JSON       *.json
 Markdown   *.md
 CSV        *.csv
 Text       *.txt
```

## Component Interaction

```
CLI Interface          Programmatic API
       │                      │
       └──────────┬───────────┘
                  │
          ┌───────▼─────────┐
          │  PPTExtractor   │◄─── configure with:
          │                 │     • output_dir
          │ • extract()     │     • logging level
          │ • _extract_*()  │
          │ • save_*()      │
          └───────┬─────────┘
                  │
          ┌───────▼──────────────┐
          │ PresentationContent  │
          │ (Structured Data)    │
          │                      │
          │ * SlideContent[]     │
          │   - TextContent[]    │
          │   - Images[]         │
          │   - Tables[][]       │
          └───────┬──────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
    ▼             ▼             ▼
  Persist       Ingest        Display
  to File     to Vector DB    to Console
  (4 formats)   (RAG)         (CLI)
```

## Class Hierarchy

```
Data Models:
─────────────
• TextContent
  ├─ text: str
  ├─ font_size: int
  ├─ bold: bool
  ├─ italic: bool
  └─ color: str

• SlideImage
  ├─ filename: str
  ├─ shape_name: str
  └─ description: str

• SlideContent
  ├─ slide_number: int
  ├─ title: str
  ├─ text_elements: List[TextContent]
  ├─ tables: List[List[List[str]]]
  ├─ images: List[SlideImage]
  ├─ notes: str
  ├─ layout_name: str
  └─ to_dict(): Dict

• PresentationContent
  ├─ filename: str
  ├─ title: str
  ├─ author: str
  ├─ slides: List[SlideContent]
  └─ total_slides: int

Processing Classes:
───────────────────
• PPTExtractor
  ├─ __init__(output_dir)
  ├─ extract(pptx_path) -> PresentationContent
  ├─ _extract_slide()
  ├─ _extract_text_content()
  ├─ _extract_table()
  ├─ _extract_image()
  ├─ save_json()
  ├─ save_markdown()
  ├─ save_csv()
  ├─ save_text()
  └─ save()

• PPTToVectorDB
  ├─ __init__(vector_db)
  ├─ ingest_pptx(pptx_path, metadata)
  ├─ ingest_pptx_directory()
  ├─ _ingest_slide()
  └─ _format_table()

Enums:
──────
• OutputFormat
  ├─ JSON
  ├─ MARKDOWN
  ├─ CSV
  └─ TEXT
```

## Processing Pipeline

```
Step 1: Load PPTX
│
├─ Open file with python-pptx
├─ Parse presentation structure
├─ Extract metadata (title, author)
└─ Get slide count

Step 2: Iterate Slides
│
├─ For each slide:
│  ├─ Extract layout
│  ├─ Extract notes
│  └─ Process shapes

Step 3: Extract Shapes
│
├─ Text shapes
│  ├─ Parse text frames
│  ├─ Extract font info
│  ├─ Extract colors
│  └─ Create TextContent objects
│
├─ Table shapes
│  ├─ Parse table structure
│  ├─ Extract cell content
│  └─ Preserve row/column structure
│
└─ Image shapes
   ├─ Extract image bytes
   ├─ Generate filename
   ├─ Save to disk (optional)
   └─ Create SlideImage metadata

Step 4: Format Output
│
├─ JSON: Serialize to JSON structure
├─ Markdown: Create formatted markdown
├─ CSV: Convert to tabular format
└─ Text: Create plain text representation

Step 5: Persist Results
│
└─ Save to specified output directory
```

## Integration Points

### With Vector Database

```
PPTExtractor          PPTToVectorDB          VectorDB
    │                      │                    │
    ├─ extract()           │                    │
    │  returns ────────┐   │                    │
    │             PresentationContent           │
    │                  │   │                    │
    │                  ├─→ ingest_pptx()       │
    │                  │   creates chunks     │
    │                  │   ├───────────────→ add(texts, metadata)
    │                  │   │              │
    │                  │   └──────────────┘
    │                  │   returns: chunks_count
    │                  │
    └──ong────────────┘
```

### With CLI

```
User Input (command line)
│
├─ argparse.parse_args()
│
├─ Validate input
│
├─ PPTExtractor.extract()
│
├─ For each format requested:
│  └─ PPTExtractor.save(format)
│
└─ Display results/progress
```

## Output Format Specifications

### JSON Output Structure
```json
{
  "filename": "string",
  "title": "string",
  "author": "string",
  "total_slides": number,
  "slides": [
    {
      "slide_number": number,
      "title": "string",
      "text_elements": [
        {
          "text": "string",
          "font_size": number,
          "bold": boolean,
          "italic": boolean,
          "color": "string"
        }
      ],
      "tables": [[[strings]]],
      "images": [
        {
          "filename": "string",
          "shape_name": "string",
          "description": "string"
        }
      ],
      "notes": "string",
      "layout_name": "string"
    }
  ]
}
```

### Markdown Output Structure
```markdown
# Presentation Title
**Author:** Name

---

## Slide 1
### Slide Title
- Text content point 1
- Text content point 2

| Header 1 | Header 2 |
|----------|----------|
| Cell 1   | Cell 2   |

#### Images
- Image name: filename.png

#### Notes
> Speaker notes here
```

### CSV Output Structure
```csv
Slide Number,Title,Content Type,Content,Notes
1,Title 1,Text,"Content text","Notes here"
1,Title 1,Table,"Col1 | Col2",""
1,Title 1,Image,"image.png",""
```

## Performance Considerations

```
Extraction Time:
│
├─ PPTX parsing: ~100ms
├─ Per slide processing: ~100ms
├─ Text extraction: ~10ms per slide
├─ Table extraction: ~20ms per table
└─ Image extraction: ~50ms per image

Output Format Conversion:
│
├─ JSON serialization: ~100ms
├─ Markdown formatting: ~150ms
├─ CSV writing: ~100ms
└─ Text formatting: ~100ms

Memory Usage:
│
├─ Raw PPTX load: ~2-5MB
├─ Extracted content: ~1-2MB per 100 slides
├─ Output in memory: ~0.5-1MB
└─ Peak usage: ~10-20MB for large presentations
```

## Extension Points

```
PPTExtractor can be extended:

├─ Custom format handlers
│  └─ Implement save_custom() method
│
├─ Custom shape processors
│  └─ Add to _extract_slide()
│
├─ Custom metadata extraction
│  └─ Extend SlideContent model
│
└─ Custom output formatting
   └─ Create new Format enum, save method

PPTToVectorDB can be extended:

├─ Custom chunk creation strategy
│  └─ Modify _ingest_slide()
│
├─ Custom metadata generation
│  └─ Extend base_metadata dict
│
└─ Custom filtering logic
   └─ Add filter methods
```

## Dependencies

```
Direct:
├─ python-pptx: PPTX file parsing
├─ langchain: Vector DB integration
├─ langchain-core: Core abstractions
└─ langchain-chroma: Chroma backend

Indirect:
├─ chromadb: Vector database
├─ lxml: XML processing
└─ pillow: Image processing (via pptx)
```

---

**This architecture enables:**
- ✅ Flexible extraction with multiple output formats
- ✅ Seamless vector database integration
- ✅ Extensible design for custom use cases
- ✅ Efficient batch processing
- ✅ CLI and programmatic access
