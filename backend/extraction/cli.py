"""Command-line interface for PPT extractor."""

import argparse
import logging
import sys
from pathlib import Path

from backend.extraction import PPTExtractor, OutputFormat, extract_pptx

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Extract content from PowerPoint presentations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract single file to JSON
  python -m backend.extraction.cli input.pptx -o output/

  # Extract to multiple formats
  python -m backend.extraction.cli input.pptx -o output/ -f json markdown csv

  # Extract images
  python -m backend.extraction.cli input.pptx -o output/ --extract-images

  # Batch process directory
  python -m backend.extraction.cli Resources/PPTs/ -o output/ --batch

  # Display to console
  python -m backend.extraction.cli input.pptx --display
        """
    )
    
    parser.add_argument(
        "input",
        help="Input PPTX file or directory (with --batch)"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="Output directory for extracted content",
        default="output"
    )
    
    parser.add_argument(
        "-f", "--formats",
        nargs="+",
        choices=["json", "markdown", "csv", "text"],
        default=["json", "markdown"],
        help="Output formats (default: json markdown)"
    )
    
    parser.add_argument(
        "-e", "--extract-images",
        action="store_true",
        help="Extract and save images from presentations"
    )
    
    parser.add_argument(
        "-b", "--batch",
        action="store_true",
        help="Process all PPTX files in directory"
    )
    
    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Process subdirectories recursively (with --batch)"
    )
    
    parser.add_argument(
        "-d", "--display",
        action="store_true",
        help="Display extraction results to console"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "--enable-ocr",
        action="store_true",
        help="Enable GLM-OCR for image text extraction"
    )
    
    parser.add_argument(
        "--ocr-backend",
        choices=["transformers", "vllm", "sglang", "ollama"],
        default="transformers",
        help="OCR backend to use (default: transformers)"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Convert format strings to OutputFormat enums
    formats = [OutputFormat(fmt) for fmt in args.formats]
    
    try:
        if args.batch:
            _process_batch(args.input, args.output, formats, 
                          args.extract_images, args.recursive, args.display,
                          args.enable_ocr, args.ocr_backend)
        else:
            _process_single(args.input, args.output, formats, 
                           args.extract_images, args.display,
                           args.enable_ocr, args.ocr_backend)
    except Exception as e:
        logger.error(f"Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def _process_single(input_path, output_dir, formats, extract_images, display, enable_ocr, ocr_backend):
    """Process a single PPTX file."""
    input_path = Path(input_path)
    
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")
    
    if not input_path.suffix.lower() == ".pptx":
        raise ValueError(f"Not a PPTX file: {input_path}")
    
    logger.info(f"Processing: {input_path.name}")
    
    # Extract with images if requested
    img_dir = Path(output_dir) / "images" if extract_images else None
    
    # Create extractor with OCR if enabled
    extractor = PPTExtractor(
        output_dir=str(img_dir) if img_dir else None,
        enable_ocr=enable_ocr,
        ocr_backend=ocr_backend
    )
    content = extractor.extract(str(input_path))
    
    # Save in requested formats
    output_path_base = Path(output_dir) / input_path.stem
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    for fmt in formats:
        output_file = f"{output_path_base}.{fmt.value}"
        extractor.save(content, str(output_file), fmt)
    
    # Display if requested
    if display:
        _display_content(content)
    
    logger.info(f"✓ Extracted {content.total_slides} slides")
    logger.info(f"✓ Saved to: {output_dir}")


def _process_batch(input_dir, output_dir, formats, extract_images, recursive, display, enable_ocr, ocr_backend):
    """Process all PPTX files in a directory."""
    input_path = Path(input_dir)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Directory not found: {input_path}")
    
    if not input_path.is_dir():
        raise ValueError(f"Not a directory: {input_path}")
    
    # Find PPTX files
    pattern = "**/*.pptx" if recursive else "*.pptx"
    pptx_files = list(input_path.glob(pattern))
    
    if not pptx_files:
        logger.warning(f"No PPTX files found in {input_path}")
        return
    
    logger.info(f"Found {len(pptx_files)} PPTX file(s)")
    
    total_slides = 0
    processed = 0
    failed = 0
    
    for pptx_file in pptx_files:
        try:
            logger.info(f"Processing: {pptx_file.name}")
            
            img_dir = Path(output_dir) / "images" if extract_images else None
            extractor = PPTExtractor(
                output_dir=str(img_dir) if img_dir else None,
                enable_ocr=enable_ocr,
                ocr_backend=ocr_backend
            )
            content = extractor.extract(str(pptx_file))
            
            output_path_base = Path(output_dir) / pptx_file.stem
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            for fmt in formats:
                output_file = f"{output_path_base}.{fmt.value}"
                extractor.save(content, str(output_file), fmt)
            
            logger.info(f"✓ {pptx_file.name} ({content.total_slides} slides)")
            total_slides += content.total_slides
            processed += 1
            
        except Exception as e:
            logger.error(f"✗ {pptx_file.name}: {e}")
            failed += 1
    
    logger.info("")
    logger.info(f"Batch processing complete:")
    logger.info(f"  Files processed: {processed}")
    logger.info(f"  Total slides: {total_slides}")
    logger.info(f"  Errors: {failed}")
    logger.info(f"  Output directory: {output_dir}")


def _display_content(content):
    """Display extracted content to console."""
    print("\n" + "="*80)
    print(f"Presentation: {content.title or content.filename}")
    print(f"Author: {content.author or 'Unknown'}")
    print(f"Total Slides: {content.total_slides}")
    print("="*80)
    
    for slide in content.slides:
        print(f"\n--- Slide {slide.slide_number} ---")
        
        if slide.title:
            print(f"Title: {slide.title}")
        
        if slide.text_elements:
            print("Content:")
            for text in slide.text_elements:
                print(f"  • {text.text}")
        
        if slide.tables:
            print("Tables:")
            for table in slide.tables:
                for row in table:
                    print("  " + " | ".join(row))
        
        if slide.images:
            print(f"Images: {len(slide.images)}")
            for img in slide.images:
                print(f"  • {img.filename}")
        
        if slide.notes:
            print(f"Notes: {slide.notes}")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()
