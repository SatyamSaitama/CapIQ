"""Schemas for knowledge base and content."""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum


class SourceType(str, Enum):
    """Type of knowledge source."""
    PPTX = "pptx"
    PDF = "pdf"
    WEB = "web"
    DATABASE = "database"


class ContentType(str, Enum):
    """Type of content chunk."""
    TEXT = "text"
    TABLE = "table"
    IMAGE = "image"
    CODE = "code"
    FORMULA = "formula"


@dataclass
class KnowledgeSource:
    """Represents a knowledge source (file, URL, etc.)."""
    id: str
    name: str
    source_type: SourceType
    path: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ContentChunk:
    """Represents a chunk of content for vectorization."""
    id: str
    content: str
    source_id: str
    content_type: ContentType = ContentType.TEXT
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
