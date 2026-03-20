"""Unit tests for PPT extractor."""

import unittest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from backend.extraction.ppt_extractor import (
    PPTExtractor, 
    OutputFormat,
    PresentationContent,
    SlideContent,
    TextContent,
    SlideImage,
)


class TestTextContent(unittest.TestCase):
    """Tests for TextContent dataclass."""
    
    def test_text_content_creation(self):
        """Test TextContent creation."""
        text = TextContent(
            text="Hello",
            font_size=12,
            bold=True,
            italic=False,
        )
        
        self.assertEqual(text.text, "Hello")
        self.assertEqual(text.font_size, 12)
        self.assertTrue(text.bold)
        self.assertFalse(text.italic)


class TestSlideContent(unittest.TestCase):
    """Tests for SlideContent dataclass."""
    
    def test_slide_content_creation(self):
        """Test SlideContent creation."""
        text = TextContent(text="Content")
        slide = SlideContent(
            slide_number=1,
            title="Slide 1",
            text_elements=[text],
            tables=[],
            images=[],
        )
        
        self.assertEqual(slide.slide_number, 1)
        self.assertEqual(slide.title, "Slide 1")
        self.assertEqual(len(slide.text_elements), 1)
        self.assertEqual(len(slide.tables), 0)
    
    def test_slide_content_to_dict(self):
        """Test SlideContent to_dict conversion."""
        text = TextContent(text="Content", bold=True)
        slide = SlideContent(
            slide_number=1,
            title="Title",
            text_elements=[text],
            tables=[],
            images=[],
        )
        
        slide_dict = slide.to_dict()
        
        self.assertIn("slide_number", slide_dict)
        self.assertIn("title", slide_dict)
        self.assertIn("text_elements", slide_dict)
        self.assertEqual(slide_dict["slide_number"], 1)
        self.assertEqual(slide_dict["title"], "Title")


class TestPresentationContent(unittest.TestCase):
    """Tests for PresentationContent dataclass."""
    
    def test_presentation_content_creation(self):
        """Test PresentationContent creation."""
        content = PresentationContent(
            filename="test.pptx",
            title="Test Presentation",
            author="Test Author",
            total_slides=3,
        )
        
        self.assertEqual(content.filename, "test.pptx")
        self.assertEqual(content.title, "Test Presentation")
        self.assertEqual(content.author, "Test Author")
        self.assertEqual(content.total_slides, 3)
        self.assertEqual(len(content.slides), 0)


class TestPPTExtractor(unittest.TestCase):
    """Tests for PPTExtractor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.extractor = PPTExtractor(output_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extractor_initialization(self):
        """Test PPTExtractor initialization."""
        extractor = PPTExtractor()
        self.assertIsNone(extractor.output_dir)
        
        extractor_with_dir = PPTExtractor(output_dir=self.temp_dir)
        self.assertEqual(extractor_with_dir.output_dir, self.temp_dir)
        self.assertTrue(os.path.exists(self.temp_dir))
    
    def test_format_table(self):
        """Test table formatting."""
        table = [
            ["Header 1", "Header 2"],
            ["Row 1 Col 1", "Row 1 Col 2"],
        ]
        
        result = self.extractor._format_table(table)
        
        self.assertIn("Header 1", result)
        self.assertIn("Header 2", result)
        self.assertIn("Row 1 Col 1", result)
        self.assertIn("|", result)
    
    @patch('builtins.open', create=True)
    def test_save_json(self, mock_open):
        """Test JSON saving."""
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        slide = SlideContent(
            slide_number=1,
            title="Title",
            text_elements=[TextContent(text="Content")],
            tables=[],
            images=[],
        )
        content = PresentationContent(
            filename="test.pptx",
            title="Test",
            slides=[slide],
            total_slides=1,
        )
        
        output_path = os.path.join(self.temp_dir, "output.json")
        self.extractor.save_json(content, output_path)
        
        mock_open.assert_called()
    
    @patch('builtins.open', create=True)
    def test_save_markdown(self, mock_open):
        """Test Markdown saving."""
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        slide = SlideContent(
            slide_number=1,
            title="Title",
            text_elements=[TextContent(text="Content")],
            tables=[],
            images=[],
        )
        content = PresentationContent(
            filename="test.pptx",
            title="Test",
            slides=[slide],
            total_slides=1,
        )
        
        output_path = os.path.join(self.temp_dir, "output.md")
        self.extractor.save_markdown(content, output_path)
        
        mock_open.assert_called()
    
    @patch('builtins.open', create=True)
    def test_save_csv(self, mock_open):
        """Test CSV saving."""
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        slide = SlideContent(
            slide_number=1,
            title="Title",
            text_elements=[TextContent(text="Content")],
            tables=[],
            images=[],
        )
        content = PresentationContent(
            filename="test.pptx",
            title="Test",
            slides=[slide],
            total_slides=1,
        )
        
        output_path = os.path.join(self.temp_dir, "output.csv")
        self.extractor.save_csv(content, output_path)
        
        mock_open.assert_called()
    
    @patch('builtins.open', create=True)
    def test_save_with_format(self, mock_open):
        """Test save with different formats."""
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        content = PresentationContent(
            filename="test.pptx",
            title="Test",
            slides=[],
            total_slides=0,
        )
        
        output_path = os.path.join(self.temp_dir, "output")
        
        # Test JSON
        self.extractor.save(content, output_path + ".json", OutputFormat.JSON)
        
        # Test Markdown
        self.extractor.save(content, output_path + ".md", OutputFormat.MARKDOWN)
        
        # Test CSV
        self.extractor.save(content, output_path + ".csv", OutputFormat.CSV)
        
        # Test Text
        self.extractor.save(content, output_path + ".txt", OutputFormat.TEXT)
        
        # Test invalid format
        with self.assertRaises(ValueError):
            self.extractor.save(content, output_path, "invalid")


class TestOutputFormat(unittest.TestCase):
    """Tests for OutputFormat enum."""
    
    def test_output_format_values(self):
        """Test OutputFormat enum values."""
        self.assertEqual(OutputFormat.JSON.value, "json")
        self.assertEqual(OutputFormat.MARKDOWN.value, "markdown")
        self.assertEqual(OutputFormat.CSV.value, "csv")
        self.assertEqual(OutputFormat.TEXT.value, "text")


if __name__ == "__main__":
    unittest.main()
