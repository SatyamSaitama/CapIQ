"""PowerPoint extractor for extracting content from PPTX files."""

import os
import json
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE_TYPE

logger = logging.getLogger(__name__)


class OutputFormat(Enum):
    """Supported output formats."""
    JSON = "json"
    MARKDOWN = "markdown"
    CSV = "csv"
    TEXT = "text"


@dataclass
class TextContent:
    """Text content from a shape."""
    text: str
    font_size: Optional[int] = None
    bold: Optional[bool] = None
    italic: Optional[bool] = None
    color: Optional[str] = None


@dataclass
class SlideImage:
    """Image metadata from a slide."""
    filename: str
    shape_name: str
    description: Optional[str] = None


@dataclass
class SlideContent:
    """Extracted content from a single slide."""
    slide_number: int
    title: Optional[str] = None
    text_elements: List[TextContent] = None
    tables: List[List[List[str]]] = None
    images: List[SlideImage] = None
    notes: Optional[str] = None
    layout_name: Optional[str] = None
    
    def __post_init__(self):
        if self.text_elements is None:
            self.text_elements = []
        if self.tables is None:
            self.tables = []
        if self.images is None:
            self.images = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "slide_number": self.slide_number,
            "title": self.title,
            "text_elements": [asdict(t) for t in self.text_elements],
            "tables": self.tables,
            "images": [asdict(img) for img in self.images],
            "notes": self.notes,
            "layout_name": self.layout_name,
        }


@dataclass
class PresentationContent:
    """Complete extracted presentation content."""
    filename: str
    title: Optional[str] = None
    author: Optional[str] = None
    slides: List[SlideContent] = None
    total_slides: int = 0
    
    def __post_init__(self):
        if self.slides is None:
            self.slides = []


class PPTExtractor:
    """Extract content from PowerPoint presentations."""
    
    def __init__(
        self,
        output_dir: Optional[str] = None,
        enable_ocr: bool = False,
        ocr_backend: str = "transformers"
    ):
        """Initialize the extractor.
        
        Args:
            output_dir: Directory to save extracted images and content.
                       If None, images are not extracted to disk.
            enable_ocr: Enable GLM-OCR for image text extraction.
            ocr_backend: OCR backend to use ("transformers", "vllm", "sglang", "ollama").
        """
        self.output_dir = output_dir
        self.enable_ocr = enable_ocr
        self.ocr_backend = ocr_backend
        self.image_enhancer = None
        
        if output_dir:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize OCR if enabled
        if enable_ocr:
            try:
                from backend.extraction.glm_ocr_integration import create_image_enhancer
                self.image_enhancer = create_image_enhancer(
                    backend=ocr_backend,
                    enable_ocr=True
                )
                logger.info(f"✓ OCR enabled with backend: {ocr_backend}")
            except Exception as e:
                logger.warning(f"⚠ OCR initialization failed: {e}")
                logger.warning("  Continuing without OCR")
                self.enable_ocr = False
    
    def extract(self, pptx_path: str) -> PresentationContent:
        """Extract all content from a PowerPoint file.
        
        Args:
            pptx_path: Path to the PPTX file.
            
        Returns:
            PresentationContent object containing all extracted content.
        """
        logger.info(f"Extracting content from: {pptx_path}")
        
        prs = Presentation(pptx_path)
        
        # Get presentation metadata
        content = PresentationContent(
            filename=os.path.basename(pptx_path),
            title=prs.core_properties.title,
            author=prs.core_properties.author,
            total_slides=len(prs.slides),
        )
        
        # Extract each slide
        for slide_num, slide in enumerate(prs.slides, 1):
            slide_content = self._extract_slide(slide, slide_num, pptx_path)
            content.slides.append(slide_content)
        
        logger.info(f"Successfully extracted {len(content.slides)} slides")
        return content
    
    def _extract_slide(self, slide, slide_number: int, pptx_path: str) -> SlideContent:
        """Extract content from a single slide."""
        slide_content = SlideContent(
            slide_number=slide_number,
            text_elements=[],
            tables=[],
            images=[],
            layout_name=slide.slide_layout.name,
        )
        
        # Extract notes
        if slide.has_notes_slide:
            notes_text = slide.notes_slide.notes_text_frame.text
            slide_content.notes = notes_text if notes_text.strip() else None
        
        # Extract content from shapes
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                # Extract title
                if shape.is_placeholder:
                    placeholder = shape.placeholder_format
                    if placeholder.type == 1:  # Title placeholder
                        slide_content.title = shape.text.strip()
                
                # Extract text
                if shape.text.strip():
                    text_content = self._extract_text_content(shape)
                    slide_content.text_elements.extend(text_content)
            
            # Extract tables
            if shape.has_table:
                table_data = self._extract_table(shape.table)
                slide_content.tables.append(table_data)
            
            # Extract images
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                image = self._extract_image(shape, slide_number, pptx_path)
                if image:
                    slide_content.images.append(image)
        
        return slide_content
    
    def _extract_text_content(self, shape) -> List[TextContent]:
        """Extract text content with formatting from a shape."""
        text_contents = []
        
        try:
            if hasattr(shape, "text_frame"):
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        if run.text.strip():
                            font = run.font
                            text_content = TextContent(
                                text=run.text,
                                font_size=font.size.pt if font.size else None,
                                bold=font.bold,
                                italic=font.italic,
                                color=self._extract_color(font),
                            )
                            text_contents.append(text_content)
        except Exception as e:
            logger.warning(f"Error extracting text content: {e}")
        
        return text_contents
    
    def _extract_table(self, table) -> List[List[str]]:
        """Extract table data."""
        table_data = []
        try:
            for row in table.rows:
                row_data = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    row_data.append(cell_text)
                table_data.append(row_data)
        except Exception as e:
            logger.warning(f"Error extracting table: {e}")
        
        return table_data
    
    def _extract_image(self, shape, slide_number: int, pptx_path: str) -> Optional[SlideImage]:
        """Extract image from a shape."""
        try:
            image = shape.image
            image_bytes = image.blob
            
            # Generate filename
            image_ext = image.ext
            filename = f"slide_{slide_number:03d}_{shape.name.replace(' ', '_')}.{image_ext}"
            
            # Save image if output directory is specified
            image_path = None
            if self.output_dir:
                image_path = os.path.join(self.output_dir, filename)
                with open(image_path, 'wb') as f:
                    f.write(image_bytes)
                logger.info(f"Extracted image: {filename}")
            
            # Extract text with OCR if enabled and image was saved
            image_text = ""
            if self.enable_ocr and self.image_enhancer and image_path:
                try:
                    enhanced_text, metadata = self.image_enhancer.enhance_image(image_path)
                    if enhanced_text:
                        image_text = enhanced_text
                        logger.info(f"  OCR extracted: {len(enhanced_text)} chars")
                except Exception as e:
                    logger.warning(f"  OCR failed: {e}")
            
            slide_image = SlideImage(
                filename=filename,
                shape_name=shape.name,
                description=shape.name,
            )
            
            # Add OCR text to image if available
            if image_text:
                slide_image.description = f"{shape.name}\n\n[OCR Text]\n{image_text}"
            
            return slide_image
        except Exception as e:
            logger.warning(f"Error extracting image: {e}")
            return None
    
    def _extract_color(self, font) -> Optional[str]:
        """Extract color from font."""
        try:
            if font.color.type:
                # Handle RGBColor object
                rgb = font.color.rgb
                if rgb:
                    # Convert RGBColor to hex string
                    r, g, b = rgb[0], rgb[1], rgb[2]
                    return f"#{r:02X}{g:02X}{b:02X}"
        except Exception as e:
            logger.debug(f"Could not extract color: {e}")
        return None
    
    def save_json(self, content: PresentationContent, output_path: str) -> None:
        """Save extracted content as JSON."""
        data = {
            "filename": content.filename,
            "title": content.title,
            "author": content.author,
            "total_slides": content.total_slides,
            "slides": [slide.to_dict() for slide in content.slides],
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved JSON to: {output_path}")
    
    def save_markdown(self, content: PresentationContent, output_path: str) -> None:
        """Save extracted content as Markdown."""
        md_lines = []
        
        # Header
        md_lines.append(f"# {content.title or content.filename}")
        if content.author:
            md_lines.append(f"**Author:** {content.author}\n")
        md_lines.append(f"**Total Slides:** {content.total_slides}\n")
        md_lines.append("---\n")
        
        # Slides
        for slide in content.slides:
            md_lines.append(f"## Slide {slide.slide_number}")
            
            if slide.title:
                md_lines.append(f"### {slide.title}")
            
            # Text content
            if slide.text_elements:
                md_lines.append("#### Content")
                for text in slide.text_elements:
                    formatted_text = text.text
                    if text.bold:
                        formatted_text = f"**{formatted_text}**"
                    if text.italic:
                        formatted_text = f"*{formatted_text}*"
                    md_lines.append(f"- {formatted_text}")
            
            # Tables
            if slide.tables:
                md_lines.append("#### Tables")
                for table in slide.tables:
                    # Create markdown table
                    if table:
                        md_lines.append("| " + " | ".join(table[0]) + " |")
                        md_lines.append("|" + "|".join(["---"] * len(table[0])) + "|")
                        for row in table[1:]:
                            md_lines.append("| " + " | ".join(row) + " |")
            
            # Images
            if slide.images:
                md_lines.append("#### Images")
                for idx, img in enumerate(slide.images, 1):
                    # Create rich image description
                    alt_text = img.description if img.description else img.filename
                    
                    # Add reference to slide title for context
                    if slide.title and slide.title.strip():
                        context = f"{slide.title} - {alt_text}"
                    else:
                        context = f"Image {idx}: {alt_text}"
                    
                    # Truncate if too long (markdown viewers have limits)
                    if len(context) > 200:
                        context = context[:197] + "..."
                    
                    # Use markdown image syntax to render images
                    # Format: ![alt text with context](path/to/image.png)
                    md_lines.append(f"![{context}](images/{img.filename})")
                    
                    # Add a brief text explanation if description contains OCR text
                    if img.description and "[OCR Text]" in img.description:
                        ocr_text = img.description.split("[OCR Text]")[-1].strip()
                        if ocr_text:
                            # Extract first 120 chars of OCR text as preview
                            preview = ocr_text[:120]
                            if len(ocr_text) > 120:
                                preview += "..."
                            md_lines.append(f"> 📄 **Contains:** {preview}")
                    
                    md_lines.append("")  # Add blank line after image
            
            # Notes
            if slide.notes:
                md_lines.append("#### Notes")
                md_lines.append(f"> {slide.notes}")
            
            md_lines.append("")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(md_lines))
        
        logger.info(f"Saved Markdown to: {output_path}")
        
        # Also save an image index if there are images
        has_images = any(slide.images for slide in content.slides)
        if has_images:
            index_path = output_path.replace(".markdown", "_image_index.markdown")
            self.save_image_index(content, index_path)
    
    def save_image_index(self, content: PresentationContent, output_path: str) -> None:
        """Save an index/guide of all images with descriptions and context."""
        md_lines = []
        
        # Header
        md_lines.append(f"# Image Index - {content.title or content.filename}")
        md_lines.append(f"**Author:** {content.author or 'Unknown'}\n")
        md_lines.append("This file provides a visual index of all images in the presentation with context.\n")
        md_lines.append("---\n")
        
        # Images grouped by slide
        for slide in content.slides:
            if slide.images:
                # Slide header
                md_lines.append(f"## Slide {slide.slide_number}: {slide.title or 'Untitled'}")
                
                # Slide context
                if slide.text_elements:
                    # Get first few key points
                    key_points = []
                    for i, text in enumerate(slide.text_elements[:3]):
                        if text.text.strip():
                            key_points.append(text.text.strip()[:100])
                    if key_points:
                        md_lines.append("**Context:**\n")
                        for point in key_points:
                            md_lines.append(f"- {point}")
                        md_lines.append("")
                
                # Images
                md_lines.append("**Images in this slide:**\n")
                for idx, img in enumerate(slide.images, 1):
                    md_lines.append(f"### Image {idx}: {img.filename}")
                    
                    # Build description from available info
                    desc_parts = []
                    desc_parts.append(f"**File:** `{img.filename}`")
                    
                    if img.description and img.description != img.shape_name:
                        desc_parts.append(f"**Description:** {img.description[:200]}")
                    else:
                        desc_parts.append(f"**Element:** {img.shape_name}")
                    
                    # Extract OCR text if available
                    if img.description and "[OCR Text]" in img.description:
                        ocr_part = img.description.split("[OCR Text]")[-1].strip()
                        if ocr_part:
                            desc_parts.append(f"\n**Extracted Text:**\n```\n{ocr_part[:500]}\n```\n")
                    
                    md_lines.append("\n".join(desc_parts))
                    
                    # Render image
                    md_lines.append(f"\n![{img.filename}](images/{img.filename})\n")
                
                md_lines.append("---\n")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(md_lines))
        
        logger.info(f"Saved Image Index to: {output_path}")
    
    def save_csv(self, content: PresentationContent, output_path: str) -> None:
        """Save extracted content as CSV."""
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow(['Slide Number', 'Title', 'Content Type', 'Content', 'Notes'])
            
            # Data
            for slide in content.slides:
                # Text content rows
                for text in slide.text_elements:
                    writer.writerow([
                        slide.slide_number,
                        slide.title or '',
                        'Text',
                        text.text,
                        slide.notes or '',
                    ])
                
                # Table rows
                for table in slide.tables:
                    for row in table:
                        writer.writerow([
                            slide.slide_number,
                            slide.title or '',
                            'Table Row',
                            ' | '.join(row),
                            '',
                        ])
                
                # Image rows
                for img in slide.images:
                    writer.writerow([
                        slide.slide_number,
                        slide.title or '',
                        'Image',
                        img.filename,
                        '',
                    ])
                
                # Add blank row for slides without content
                if not slide.text_elements and not slide.tables and not slide.images:
                    writer.writerow([
                        slide.slide_number,
                        slide.title or '',
                        'Empty',
                        '',
                        slide.notes or '',
                    ])
        
        logger.info(f"Saved CSV to: {output_path}")
    
    def save_text(self, content: PresentationContent, output_path: str) -> None:
        """Save extracted content as plain text."""
        lines = []
        
        # Header
        lines.append(f"{'=' * 80}")
        lines.append(f"Presentation: {content.title or content.filename}")
        if content.author:
            lines.append(f"Author: {content.author}")
        lines.append(f"Total Slides: {content.total_slides}")
        lines.append(f"{'=' * 80}\n")
        
        # Slides
        for slide in content.slides:
            lines.append(f"\n{'=' * 80}")
            lines.append(f"SLIDE {slide.slide_number}")
            lines.append(f"{'=' * 80}")
            
            if slide.title:
                lines.append(f"\nTitle: {slide.title}")
            
            if slide.text_elements:
                lines.append("\nContent:")
                for text in slide.text_elements:
                    lines.append(f"  - {text.text}")
            
            if slide.tables:
                lines.append("\nTables:")
                for table in slide.tables:
                    for row in table:
                        lines.append("  " + " | ".join(row))
                    lines.append("")
            
            if slide.images:
                lines.append("\nImages:")
                for img in slide.images:
                    lines.append(f"  - {img.description} ({img.filename})")
            
            if slide.notes:
                lines.append(f"\nNotes: {slide.notes}")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
        
        logger.info(f"Saved text to: {output_path}")
    
    def save(self, content: PresentationContent, output_path: str, 
             format: OutputFormat = OutputFormat.JSON) -> None:
        """Save extracted content in specified format.
        
        Args:
            content: PresentationContent to save.
            output_path: Path to output file.
            format: Output format (JSON, Markdown, CSV, or Text).
        """
        if format == OutputFormat.JSON:
            self.save_json(content, output_path)
        elif format == OutputFormat.MARKDOWN:
            self.save_markdown(content, output_path)
        elif format == OutputFormat.CSV:
            self.save_csv(content, output_path)
        elif format == OutputFormat.TEXT:
            self.save_text(content, output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")


def extract_pptx(pptx_path: str, output_dir: Optional[str] = None, 
                 formats: Optional[List[OutputFormat]] = None) -> PresentationContent:
    """Convenience function to extract and save PPTX content.
    
    Args:
        pptx_path: Path to PPTX file.
        output_dir: Directory to save extracted content and images.
        formats: List of output formats. If None, defaults to [JSON, Markdown].
    
    Returns:
        PresentationContent object.
    """
    if formats is None:
        formats = [OutputFormat.JSON, OutputFormat.MARKDOWN]
    
    extractor = PPTExtractor(output_dir=output_dir)
    content = extractor.extract(pptx_path)
    
    if output_dir:
        filename_base = Path(pptx_path).stem
        for fmt in formats:
            output_path = os.path.join(
                output_dir, 
                f"{filename_base}.{fmt.value}"
            )
            extractor.save(content, output_path, fmt)
    
    return content
