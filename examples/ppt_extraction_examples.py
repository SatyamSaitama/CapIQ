"""Example usage of the PPT extractor."""

import logging
from pathlib import Path

from backend.extraction import PPTExtractor, OutputFormat, extract_pptx, PPTToVectorDB

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_basic_extraction():
    """Example 1: Basic extraction to JSON."""
    print("\n" + "="*80)
    print("Example 1: Basic extraction to JSON")
    print("="*80)
    
    pptx_path = "Resources/PPTs/example.pptx"  # Replace with your PPT
    output_dir = "output/extracted_content"
    
    if not Path(pptx_path).exists():
        print(f"Note: {pptx_path} not found. Skipping this example.")
        return
    
    # Extract and save as JSON
    content = extract_pptx(
        pptx_path=pptx_path,
        output_dir=output_dir,
        formats=[OutputFormat.JSON, OutputFormat.MARKDOWN]
    )
    
    print(f"\n✓ Extracted {content.total_slides} slides from {content.filename}")
    print(f"  Saved to: {output_dir}")


def example_multiple_formats():
    """Example 2: Extract to multiple formats."""
    print("\n" + "="*80)
    print("Example 2: Extracting to multiple formats")
    print("="*80)
    
    pptx_path = "Resources/PPTs/example.pptx"  # Replace with your PPT
    output_dir = "output/multi_format"
    
    if not Path(pptx_path).exists():
        print(f"Note: {pptx_path} not found. Skipping this example.")
        return
    
    # Extract to all formats
    content = extract_pptx(
        pptx_path=pptx_path,
        output_dir=output_dir,
        formats=[
            OutputFormat.JSON,
            OutputFormat.MARKDOWN,
            OutputFormat.CSV,
            OutputFormat.TEXT
        ]
    )
    
    print(f"\n✓ Extracted {content.total_slides} slides in all formats:")
    print(f"  - JSON format: {output_dir}/{Path(pptx_path).stem}.json")
    print(f"  - Markdown format: {output_dir}/{Path(pptx_path).stem}.markdown")
    print(f"  - CSV format: {output_dir}/{Path(pptx_path).stem}.csv")
    print(f"  - Text format: {output_dir}/{Path(pptx_path).stem}.text")


def example_programmatic_access():
    """Example 3: Programmatic access to extracted content."""
    print("\n" + "="*80)
    print("Example 3: Programmatic access to extracted content")
    print("="*80)
    
    pptx_path = "Resources/PPTs/example.pptx"  # Replace with your PPT
    
    if not Path(pptx_path).exists():
        print(f"Note: {pptx_path} not found. Skipping this example.")
        return
    
    extractor = PPTExtractor()
    content = extractor.extract(pptx_path)
    
    print(f"\n✓ Presentation: {content.title or content.filename}")
    print(f"  Author: {content.author or 'Unknown'}")
    print(f"  Total Slides: {content.total_slides}")
    
    # Access individual slides
    for slide in content.slides:
        print(f"\n  Slide {slide.slide_number}: {slide.title}")
        print(f"    - Text elements: {len(slide.text_elements)}")
        print(f"    - Tables: {len(slide.tables)}")
        print(f"    - Images: {len(slide.images)}")
        if slide.notes:
            print(f"    - Notes: {slide.notes[:100]}...")


def example_directory_batch():
    """Example 4: Batch process all PPTs in a directory."""
    print("\n" + "="*80)
    print("Example 4: Batch processing directory")
    print("="*80)
    
    ppt_directory = "Resources/PPTs"
    output_dir = "output/batch_extracted"
    
    if not Path(ppt_directory).exists():
        print(f"Note: {ppt_directory} not found. Skipping this example.")
        return
    
    # Find all PPTX files
    pptx_files = list(Path(ppt_directory).glob("*.pptx"))
    
    if not pptx_files:
        print(f"No PPTX files found in {ppt_directory}")
        return
    
    print(f"\nFound {len(pptx_files)} PPTX file(s):")
    for pptx_file in pptx_files:
        print(f"  - {pptx_file.name}")
    
    for pptx_file in pptx_files:
        content = extract_pptx(
            pptx_path=str(pptx_file),
            output_dir=output_dir,
            formats=[OutputFormat.JSON]
        )
        print(f"✓ Processed {pptx_file.name}")


def example_image_extraction():
    """Example 5: Extract images from PPT."""
    print("\n" + "="*80)
    print("Example 5: Extracting images from PPT")
    print("="*80)
    
    pptx_path = "Resources/PPTs/example.pptx"  # Replace with your PPT
    output_dir = "output/extracted_images"
    
    if not Path(pptx_path).exists():
        print(f"Note: {pptx_path} not found. Skipping this example.")
        return
    
    # Extract with image directory
    extractor = PPTExtractor(output_dir=output_dir)
    content = extractor.extract(pptx_path)
    
    total_images = sum(len(slide.images) for slide in content.slides)
    print(f"\n✓ Extracted {total_images} images from {content.total_slides} slides")
    print(f"  Saved to: {output_dir}")
    
    # Show image details
    for slide in content.slides:
        if slide.images:
            print(f"\n  Slide {slide.slide_number}: {len(slide.images)} image(s)")
            for img in slide.images:
                print(f"    - {img.filename}")


def example_vector_db_integration():
    """Example 6: Ingest PPT into vector database."""
    print("\n" + "="*80)
    print("Example 6: Vector Database Integration")
    print("="*80)
    
    print("\nNote: This example requires a configured vector database.")
    print("Uncomment and configure if VectorDB is available.\n")
    
    # Uncomment when vector_db is configured:
    # from backend.ingestion.vector_db import VectorDB
    # 
    # pptx_path = "Resources/PPTs/example.pptx"
    # 
    # if not Path(pptx_path).exists():
    #     print(f"Note: {pptx_path} not found. Skipping this example.")
    #     return
    # 
    # # Initialize vector DB
    # vector_db = VectorDB()
    # 
    # # Create ingestion interface
    # ingestion = PPTToVectorDB(vector_db)
    # 
    # # Ingest single file
    # chunks = ingestion.ingest_pptx(pptx_path, metadata={"category": "training"})
    # print(f"✓ Ingested {chunks} chunks into vector database")
    # 
    # # Or ingest entire directory
    # stats = ingestion.ingest_pptx_directory(
    #     "Resources/PPTs",
    #     recursive=True,
    #     metadata={"source": "training_materials"}
    # )
    # print(f"✓ Batch ingestion complete:")
    # print(f"  Files processed: {stats['files_processed']}")
    # print(f"  Chunks ingested: {stats['total_chunks']}")
    # print(f"  Errors: {stats['files_failed']}")


if __name__ == "__main__":
    print("\n" + "="*80)
    print("PPT Extractor - Usage Examples")
    print("="*80)
    
    # Run examples
    example_basic_extraction()
    example_multiple_formats()
    example_programmatic_access()
    example_directory_batch()
    example_image_extraction()
    example_vector_db_integration()
    
    print("\n" + "="*80)
    print("Examples complete!")
    print("="*80 + "\n")
