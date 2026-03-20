"""Configuration for backend services."""

import os
from pathlib import Path

# Database configuration
BACKEND_DIR = Path(__file__).parent
PROJECT_ROOT = BACKEND_DIR.parent

# Chroma vector database path
CHROMA_DB_PATH = str(PROJECT_ROOT / "chroma_db")

# API configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

# Model configuration
GLM_OCR_BACKEND = os.getenv("GLM_OCR_BACKEND", "transformers")
GLM_OCR_MODEL = os.getenv("GLM_OCR_MODEL", "zai-org/GLM-OCR")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
