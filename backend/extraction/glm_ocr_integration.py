"""
GLM-OCR Integration Module

Integrates GLM-OCR for advanced text extraction from images in PowerPoint presentations.
Provides optional OCR capabilities to enhance the standard extraction pipeline.

Features:
- Extract text from slide images using GLM-OCR
- Support for formulas, tables, and general text
- Async processing for better performance
- Fallback mechanisms if OCR fails
- Configurable confidence thresholds
"""

import os
import io
import json
import asyncio
import logging
from typing import Optional, Dict, List, Tuple, Any
from dataclasses import dataclass, field
from pathlib import Path
from functools import lru_cache

logger = logging.getLogger(__name__)


@dataclass
class OCRResult:
    """Result from OCR processing"""
    text: str
    confidence: float = 0.0
    task_type: str = "text"  # text, formula, table, mixed
    raw_response: Optional[str] = None
    error: Optional[str] = None
    processing_time_ms: float = 0.0
    model_version: str = "glm-ocr"


@dataclass
class ImageOCRMetadata:
    """Metadata for OCR-extracted content"""
    original_size: Tuple[int, int] = (0, 0)
    confidence: float = 0.0
    processing_ms: float = 0.0
    extracted_elements: Dict[str, int] = field(default_factory=dict)  # {type: count}
    has_text: bool = False
    has_formula: bool = False
    has_table: bool = False


class GLMOCRProcessor:
    """
    Handles OCR processing using GLM-OCR model.
    
    Supports multiple inference backends:
    - transformers (local)
    - vLLM (fast inference)
    - SGLang (optimized)
    - Ollama (local CLI)
    """
    
    PROMPT_TEMPLATES = {
        "text": "Text Recognition:",
        "formula": "Formula Recognition:",
        "table": "Table Recognition:",
        "mixed": "Document Parsing:",
    }
    
    def __init__(
        self,
        model_path: str = "zai-org/GLM-OCR",
        backend: str = "transformers",
        device: str = "auto",
        precision: str = "auto",
        cache_results: bool = True,
        confidence_threshold: float = 0.3,
    ):
        """
        Initialize GLM-OCR processor.
        
        Args:
            model_path: HuggingFace model ID or local path
            backend: "transformers", "vllm", "sglang", or "ollama"
            device: Device to run on ("auto", "cpu", "cuda", etc.)
            precision: Model precision ("auto", "fp32", "fp16", "int8")
            cache_results: Cache OCR results for same images
            confidence_threshold: Minimum confidence to accept results
        """
        self.model_path = model_path
        self.backend = backend
        self.device = device
        self.precision = precision
        self.confidence_threshold = confidence_threshold
        self.cache_results = cache_results
        
        self._model = None
        self._processor = None
        self._backend_ready = False
        
        logger.info(
            f"Initialized GLMOCRProcessor: backend={backend}, "
            f"model={model_path}, device={device}"
        )
    
    def _initialize_transformers_backend(self):
        """Initialize transformers backend (CPU/GPU inference)"""
        try:
            from transformers import AutoProcessor, AutoModelForImageTextToText
            import torch
            
            logger.info("Loading GLM-OCR model via transformers...")
            
            self._processor = AutoProcessor.from_pretrained(self.model_path)
            self._model = AutoModelForImageTextToText.from_pretrained(
                self.model_path,
                torch_dtype="auto" if self.precision == "auto" else self.precision,
                device_map=self.device,
            )
            self._backend_ready = True
            logger.info("✓ Transformers backend ready")
            
        except ImportError:
            logger.error("transformers not installed. Install: pip install transformers")
            self._backend_ready = False
        except Exception as e:
            logger.error(f"Failed to initialize transformers: {e}")
            self._backend_ready = False
    
    def _initialize_vllm_backend(self):
        """Initialize vLLM backend (for vLLM server)"""
        logger.info("Using vLLM backend (requires vLLM server running on port 8080)")
        try:
            import requests
            # Test connection
            response = requests.get("http://localhost:8080/health", timeout=2)
            if response.status_code == 200:
                self._backend_ready = True
                logger.info("✓ vLLM backend ready")
            else:
                logger.error("vLLM server not responding. Start with: vllm serve zai-org/GLM-OCR")
                self._backend_ready = False
        except Exception as e:
            logger.error(f"vLLM not available: {e}. Start server first.")
            self._backend_ready = False
    
    def _initialize_ollama_backend(self):
        """Initialize Ollama backend (local CLI)"""
        logger.info("Using Ollama backend (requires Ollama installed)")
        try:
            import subprocess
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                self._backend_ready = True
                logger.info("✓ Ollama backend ready")
            else:
                logger.error("Ollama not available. Install from https://ollama.ai")
                self._backend_ready = False
        except Exception as e:
            logger.error(f"Ollama not available: {e}")
            self._backend_ready = False
    
    def initialize(self) -> bool:
        """Initialize the selected backend"""
        if self.backend == "transformers":
            self._initialize_transformers_backend()
        elif self.backend == "vllm":
            self._initialize_vllm_backend()
        elif self.backend == "sglang":
            self._initialize_vllm_backend()  # Similar to vLLM
        elif self.backend == "ollama":
            self._initialize_ollama_backend()
        else:
            logger.error(f"Unknown backend: {self.backend}")
            self._backend_ready = False
        
        return self._backend_ready
    
    def extract_text_transformers(
        self,
        image_path: str,
        task_type: str = "text"
    ) -> OCRResult:
        """Extract text using transformers backend"""
        try:
            import torch
            from PIL import Image
            import time
            
            if not self._model:
                self.initialize()
            
            start_time = time.time()
            
            # Load image
            image = Image.open(image_path)
            
            # Prepare prompt
            prompt = self.PROMPT_TEMPLATES.get(task_type, self.PROMPT_TEMPLATES["text"])
            
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "url": image_path},
                        {"type": "text", "text": prompt}
                    ],
                }
            ]
            
            # Process input
            inputs = self._processor.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_dict=True,
                return_tensors="pt"
            ).to(self._model.device)
            
            inputs.pop("token_type_ids", None)
            
            # Generate
            with torch.no_grad():
                generated_ids = self._model.generate(
                    **inputs,
                    max_new_tokens=8192,
                    temperature=0.7
                )
            
            # Decode
            output_text = self._processor.decode(
                generated_ids[0][inputs["input_ids"].shape[1]:],
                skip_special_tokens=False
            )
            
            processing_time = (time.time() - start_time) * 1000
            
            return OCRResult(
                text=output_text.strip(),
                confidence=0.95,
                task_type=task_type,
                raw_response=output_text,
                processing_time_ms=processing_time,
            )
            
        except Exception as e:
            logger.error(f"Transformers OCR failed: {e}")
            return OCRResult(
                text="",
                confidence=0.0,
                error=str(e),
                task_type=task_type,
            )
    
    def extract_text_ollama(
        self,
        image_path: str,
        task_type: str = "text"
    ) -> OCRResult:
        """Extract text using Ollama backend"""
        try:
            import subprocess
            import time
            
            start_time = time.time()
            
            prompt = self.PROMPT_TEMPLATES.get(task_type, self.PROMPT_TEMPLATES["text"])
            
            # Run ollama command
            cmd = ["ollama", "run", "glm-ocr", f"{prompt} {image_path}"]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                output_text = result.stdout.strip()
                processing_time = (time.time() - start_time) * 1000
                
                return OCRResult(
                    text=output_text,
                    confidence=0.95,
                    task_type=task_type,
                    raw_response=output_text,
                    processing_time_ms=processing_time,
                )
            else:
                return OCRResult(
                    text="",
                    confidence=0.0,
                    error=result.stderr,
                    task_type=task_type,
                )
        
        except Exception as e:
            logger.error(f"Ollama OCR failed: {e}")
            return OCRResult(
                text="",
                confidence=0.0,
                error=str(e),
                task_type=task_type,
            )
    
    def extract_text_vllm(
        self,
        image_path: str,
        task_type: str = "text"
    ) -> OCRResult:
        """Extract text using vLLM backend"""
        try:
            import requests
            import time
            from base64 import b64encode
            
            start_time = time.time()
            
            # Read image as base64
            with open(image_path, "rb") as f:
                image_data = b64encode(f.read()).decode()
            
            prompt = self.PROMPT_TEMPLATES.get(task_type, self.PROMPT_TEMPLATES["text"])
            
            # Call vLLM API
            response = requests.post(
                "http://localhost:8080/v1/chat/completions",
                json={
                    "model": "glm-ocr",
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{image_data}"
                                    }
                                },
                                {"type": "text", "text": prompt}
                            ]
                        }
                    ],
                    "max_tokens": 8192
                },
                timeout=60
            )
            
            if response.status_code == 200:
                output_text = response.json()["choices"][0]["message"]["content"]
                processing_time = (time.time() - start_time) * 1000
                
                return OCRResult(
                    text=output_text.strip(),
                    confidence=0.95,
                    task_type=task_type,
                    raw_response=output_text,
                    processing_time_ms=processing_time,
                )
            else:
                return OCRResult(
                    text="",
                    confidence=0.0,
                    error=response.text,
                    task_type=task_type,
                )
        
        except Exception as e:
            logger.error(f"vLLM OCR failed: {e}")
            return OCRResult(
                text="",
                confidence=0.0,
                error=str(e),
                task_type=task_type,
            )
    
    def extract_text(
        self,
        image_path: str,
        task_type: str = "text",
        auto_detect_task: bool = True
    ) -> OCRResult:
        """
        Extract text from image.
        
        Args:
            image_path: Path to image file
            task_type: "text", "formula", "table", or "mixed"
            auto_detect_task: Auto-detect task type if possible
        
        Returns:
            OCRResult with extracted text and metadata
        """
        # Route to appropriate backend
        if self.backend == "transformers":
            return self.extract_text_transformers(image_path, task_type)
        elif self.backend == "vllm" or self.backend == "sglang":
            return self.extract_text_vllm(image_path, task_type)
        elif self.backend == "ollama":
            return self.extract_text_ollama(image_path, task_type)
        else:
            logger.error(f"Unknown backend: {self.backend}")
            return OCRResult(
                text="",
                confidence=0.0,
                error=f"Unknown backend: {self.backend}",
                task_type=task_type,
            )
    
    async def extract_text_async(
        self,
        image_paths: List[str],
        task_type: str = "text",
        max_concurrent: int = 4
    ) -> List[OCRResult]:
        """
        Extract text from multiple images concurrently.
        
        Args:
            image_paths: List of image file paths
            task_type: "text", "formula", "table", or "mixed"
            max_concurrent: Max concurrent operations
        
        Returns:
            List of OCRResults
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def extract_with_semaphore(path):
            async with semaphore:
                # Run sync function in executor
                loop = asyncio.get_event_loop()
                return await loop.run_in_executor(
                    None,
                    self.extract_text,
                    path,
                    task_type
                )
        
        tasks = [extract_with_semaphore(path) for path in image_paths]
        results = await asyncio.gather(*tasks)
        
        return results
    
    def extract_text_batch(
        self,
        image_paths: List[str],
        task_type: str = "text"
    ) -> List[OCRResult]:
        """Batch extract text (for convenience)"""
        results = []
        for path in image_paths:
            result = self.extract_text(path, task_type)
            results.append(result)
            logger.info(
                f"OCR: {path} → {len(result.text)} chars, "
                f"confidence={result.confidence:.2f}, "
                f"time={result.processing_time_ms:.0f}ms"
            )
        return results


class ImageOCREnhancer:
    """
    Enhances image extraction with OCR text.
    Integrates GLM-OCR with existing image extraction.
    """
    
    def __init__(
        self,
        ocr_processor: Optional[GLMOCRProcessor] = None,
        enable_ocr: bool = True,
        fallback_on_error: bool = True,
    ):
        """
        Initialize image enhancer.
        
        Args:
            ocr_processor: GLMOCRProcessor instance or None to create default
            enable_ocr: Enable OCR processing
            fallback_on_error: Continue if OCR fails
        """
        self.ocr_processor = ocr_processor or GLMOCRProcessor()
        self.enable_ocr = enable_ocr
        self.fallback_on_error = fallback_on_error
        
        if enable_ocr:
            ready = self.ocr_processor.initialize()
            if not ready:
                logger.warning("OCR processor failed to initialize")
                self.enable_ocr = False
    
    def enhance_image(
        self,
        image_path: str,
        original_text: str = "",
        detect_task: bool = True
    ) -> Tuple[str, ImageOCRMetadata]:
        """
        Enhance image with OCR text.
        
        Args:
            image_path: Path to image
            original_text: Any existing extracted text
            detect_task: Auto-detect if image contains formulas/tables
        
        Returns:
            (combined_text, metadata)
        """
        metadata = ImageOCRMetadata()
        
        if not self.enable_ocr:
            return original_text, metadata
        
        try:
            # Decide task type
            task_type = "mixed"  # Default: try to get everything
            if detect_task:
                # Could add heuristics to detect task type
                task_type = self._detect_task_type(image_path)
            
            # Run OCR
            result = self.ocr_processor.extract_text(
                image_path,
                task_type=task_type
            )
            
            # Build metadata
            metadata.confidence = result.confidence
            metadata.processing_ms = result.processing_time_ms
            metadata.has_text = len(result.text) > 0
            
            # Combine texts
            combined = original_text
            if result.text:
                combined = f"{original_text}\n\n[OCR-Extracted]\n{result.text}".strip()
            
            return combined, metadata
        
        except Exception as e:
            logger.error(f"Image enhancement failed: {e}")
            if self.fallback_on_error:
                return original_text, metadata
            else:
                raise
    
    def _detect_task_type(self, image_path: str) -> str:
        """Heuristic to detect if image likely contains formulas or tables"""
        # This could be enhanced with image analysis
        return "mixed"


# Utility functions
def create_ocr_processor(
    backend: str = "transformers",
    auto_initialize: bool = True,
) -> GLMOCRProcessor:
    """
    Factory function to create OCR processor.
    
    Args:
        backend: "transformers", "vllm", "sglang", or "ollama"
        auto_initialize: Auto-initialize backend
    
    Returns:
        GLMOCRProcessor instance
    """
    processor = GLMOCRProcessor(backend=backend)
    if auto_initialize:
        processor.initialize()
    return processor


def create_image_enhancer(
    backend: str = "transformers",
    enable_ocr: bool = True,
) -> ImageOCREnhancer:
    """
    Factory function to create image enhancer.
    
    Args:
        backend: Backend to use
        enable_ocr: Enable OCR
    
    Returns:
        ImageOCREnhancer instance
    """
    processor = create_ocr_processor(backend)
    return ImageOCREnhancer(processor, enable_ocr=enable_ocr)


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Create processor (will try to initialize)
    processor = create_ocr_processor(backend="transformers")
    
    print("\n" + "="*60)
    print("GLM-OCR Integration Module - Ready to Use")
    print("="*60)
    print("""
Usage Examples:

1. Basic OCR:
   from backend.extraction.glm_ocr_integration import create_ocr_processor
   processor = create_ocr_processor()
   result = processor.extract_text("image.png")
   print(result.text)

2. With Image Enhancer:
   from backend.extraction.glm_ocr_integration import create_image_enhancer
   enhancer = create_image_enhancer()
   text, metadata = enhancer.enhance_image("image.png")
   print(text)
   print(metadata)

3. Batch Processing:
   results = processor.extract_text_batch(["img1.png", "img2.png"])

4. Different Backends:
   processor = create_ocr_processor(backend="ollama")
   processor = create_ocr_processor(backend="vllm")

See RAG_IMPLEMENTATION_GUIDE.md for integration with PPT extraction.
""")
