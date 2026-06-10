"""Tests for the AI engine module."""

import unittest
from unittest.mock import patch, MagicMock

from feedmind.ai_engine import AIEngine


class TestAIEngineInit(unittest.TestCase):
    """Test AIEngine initialization."""

    def test_init_default(self):
        """Test AIEngine initializes with default parameters."""
        engine = AIEngine()
        self.assertIsNotNone(engine)

    def test_init_with_provider(self):
        """Test AIEngine initializes with a specific provider."""
        engine = AIEngine(provider="openai")
        self.assertIsNotNone(engine)

    def test_init_with_api_key(self):
        """Test AIEngine initializes with an API key."""
        engine = AIEngine(provider="openai", api_key="test-key-123")
        self.assertIsNotNone(engine)


class TestSummarization(unittest.TestCase):
    """Test AI summarization functionality."""

    @patch("feedmind.ai_engine.AIEngine._call_api")
    def test_generate_summary(self, mock_call_api):
        """Test generating a summary from article content."""
        mock_call_api.return_value = "This is a generated summary of the article."

        engine = AIEngine(provider="openai", api_key="test-key")
        summary = engine.summarize(
            title="AI Breakthrough in 2026",
            content="Researchers have made significant progress in artificial intelligence, "
            "achieving new milestones in natural language understanding and generation.",
        )

        self.assertIsNotNone(summary)
        self.assertIsInstance(summary, str)
        self.assertTrue(len(summary) > 0)
        mock_call_api.assert_called_once()

    @patch("feedmind.ai_engine.AIEngine._call_api")
    def test_generate_summary_empty_content(self, mock_call_api):
        """Test summarization with empty content returns fallback."""
        mock_call_api.return_value = ""

        engine = AIEngine(provider="openai", api_key="test-key")
        summary = engine.summarize(title="Empty Article", content="")

        # Should handle empty content gracefully
        self.assertIsNotNone(summary)


class TestTagExtraction(unittest.TestCase):
    """Test AI tag extraction functionality."""

    @patch("feedmind.ai_engine.AIEngine._call_api")
    def test_extract_tags(self, mock_call_api):
        """Test extracting tags from article content."""
        mock_call_api.return_value = '["python", "ai", "machine-learning"]'

        engine = AIEngine(provider="openai", api_key="test-key")
        tags = engine.extract_tags(
            title="Python AI Tutorial",
            content="Learn how to build AI applications using Python and machine learning.",
        )

        self.assertIsInstance(tags, list)
        self.assertIn("python", tags)
        self.assertIn("ai", tags)
        mock_call_api.assert_called_once()

    @patch("feedmind.ai_engine.AIEngine._call_api")
    def test_extract_tags_empty_content(self, mock_call_api):
        """Test tag extraction with empty content."""
        mock_call_api.return_value = "[]"

        engine = AIEngine(provider="openai", api_key="test-key")
        tags = engine.extract_tags(title="No Content", content="")

        self.assertIsInstance(tags, list)
        self.assertEqual(len(tags), 0)


if __name__ == "__main__":
    unittest.main()
