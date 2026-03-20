"""Integration between PPT extractor and vector database."""

import logging
from typing import List, Optional
from pathlib import Path

from backend.extraction.ppt_extractor import PPTExtractor, PresentationContent, SlideContent

logger = logging.getLogger(__name__)


class PPTToVectorDB:
    """Convert extracted PPT content to vector database entries."""
    
    def __init__(self, vector_db):
        """Initialize with vector DB instance.
        
        Args:
            vector_db: VectorDB instance from backend.ingestion.vector_db
        """
        self.vector_db = vector_db
    
    def ingest_pptx(self, pptx_path: str, metadata: Optional[dict] = None) -> int:
        """Extract and ingest PPTX file into vector DB.
        
        Args:
            pptx_path: Path to PPTX file.
            metadata: Optional additional metadata for the document.
            
        Returns:
            Number of chunks ingested.
        """
        logger.info(f"Ingesting PPTX: {pptx_path}")
        
        extractor = PPTExtractor()
        content = extractor.extract(pptx_path)
        
        chunks_count = 0
        
        # Create base metadata
        base_metadata = {
            "source": "pptx",
            "filename": content.filename,
            "title": content.title,
            "author": content.author,
            "total_slides": content.total_slides,
        }
        
        if metadata:
            base_metadata.update(metadata)
        
        # Ingest each slide
        for slide in content.slides:
            chunks_count += self._ingest_slide(slide, base_metadata)
        
        logger.info(f"Successfully ingested {chunks_count} chunks from {content.filename}")
        return chunks_count
    
    def _ingest_slide(self, slide: SlideContent, base_metadata: dict) -> int:
        """Ingest a single slide into vector DB."""
        chunks_count = 0
        
        # Slide metadata
        slide_metadata = {
            **base_metadata,
            "slide_number": slide.slide_number,
            "slide_title": slide.title,
            "layout": slide.layout_name,
        }
        
        # Ingest text content
        if slide.text_elements:
            text_content = " ".join([t.text for t in slide.text_elements])
            if text_content.strip():
                # Create chunk for slide content
                chunk_metadata = {
                    **slide_metadata,
                    "content_type": "text",
                }
                self.vector_db.add([text_content], [chunk_metadata])
                chunks_count += 1
        
        # Ingest tables
        if slide.tables:
            for table_idx, table in enumerate(slide.tables):
                table_text = self._format_table(table)
                chunk_metadata = {
                    **slide_metadata,
                    "content_type": "table",
                    "table_index": table_idx,
                }
                self.vector_db.add([table_text], [chunk_metadata])
                chunks_count += 1
        
        # Ingest image descriptions
        if slide.images:
            for img in slide.images:
                image_text = f"Image: {img.description or img.filename}"
                chunk_metadata = {
                    **slide_metadata,
                    "content_type": "image",
                    "image_filename": img.filename,
                    "image_name": img.shape_name,
                }
                self.vector_db.add([image_text], [chunk_metadata])
                chunks_count += 1
        
        # Ingest notes
        if slide.notes:
            chunk_metadata = {
                **slide_metadata,
                "content_type": "notes",
            }
            self.vector_db.add([slide.notes], [chunk_metadata])
            chunks_count += 1
        
        return chunks_count
    
    def _format_table(self, table: List[List[str]]) -> str:
        """Format table data as text."""
        lines = []
        for row in table:
            lines.append(" | ".join(row))
        return "\n".join(lines)
    
    def ingest_pptx_directory(self, directory: str, 
                              recursive: bool = True,
                              metadata: Optional[dict] = None) -> dict:
        """Extract and ingest all PPTX files from a directory.
        
        Args:
            directory: Directory containing PPTX files.
            recursive: Whether to search subdirectories.
            metadata: Optional additional metadata for documents.
            
        Returns:
            Dictionary with ingestion statistics.
        """
        logger.info(f"Ingesting PPTX files from: {directory}")
        
        path = Path(directory)
        pattern = "**/*.pptx" if recursive else "*.pptx"
        
        stats = {
            "files_processed": 0,
            "files_failed": 0,
            "total_chunks": 0,
            "errors": [],
        }
        
        for pptx_file in path.glob(pattern):
            try:
                chunks = self.ingest_pptx(str(pptx_file), metadata)
                stats["files_processed"] += 1
                stats["total_chunks"] += chunks
                logger.info(f"✓ Ingested {pptx_file.name} ({chunks} chunks)")
            except Exception as e:
                stats["files_failed"] += 1
                stats["errors"].append({
                    "file": str(pptx_file),
                    "error": str(e),
                })
                logger.error(f"✗ Failed to ingest {pptx_file.name}: {e}")
        
        logger.info(
            f"Ingestion complete: {stats['files_processed']} files, "
            f"{stats['total_chunks']} chunks, {stats['files_failed']} errors"
        )
        
        return stats
