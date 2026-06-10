"""Tests for the feed_parser module."""

import unittest
from unittest.mock import patch, MagicMock

from feedmind.feed_parser import FeedParser


class TestFeedParserInit(unittest.TestCase):
    """Test FeedParser class initialization."""

    def test_init_default(self):
        """Test FeedParser initializes with default parameters."""
        parser = FeedParser()
        self.assertIsNotNone(parser)

    def test_init_with_url(self):
        """Test FeedParser initializes with a feed URL."""
        parser = FeedParser("https://example.com/feed.xml")
        self.assertIsNotNone(parser)


class TestParseRSSFeed(unittest.TestCase):
    """Test parsing RSS feeds with mock data."""

    @patch("feedmind.feed_parser.feedparser.parse")
    def test_parse_simple_rss_feed(self, mock_parse):
        """Test parsing a simple RSS feed."""
        mock_feed = MagicMock()
        mock_feed.entries = [
            {
                "title": "Test Article 1",
                "link": "https://example.com/article1",
                "description": "Description of article 1",
                "published": "2026-01-01T00:00:00Z",
                "id": "article1",
            },
            {
                "title": "Test Article 2",
                "link": "https://example.com/article2",
                "description": "Description of article 2",
                "published": "2026-01-02T00:00:00Z",
                "id": "article2",
            },
        ]
        mock_parse.return_value = mock_feed

        parser = FeedParser()
        entries = parser.parse("https://example.com/feed.xml")

        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["title"], "Test Article 1")
        self.assertEqual(entries[1]["title"], "Test Article 2")

    @patch("feedmind.feed_parser.feedparser.parse")
    def test_parse_empty_feed(self, mock_parse):
        """Test parsing an empty RSS feed."""
        mock_feed = MagicMock()
        mock_feed.entries = []
        mock_parse.return_value = mock_feed

        parser = FeedParser()
        entries = parser.parse("https://example.com/empty.xml")

        self.assertEqual(len(entries), 0)


class TestParseAtomFeed(unittest.TestCase):
    """Test parsing Atom feeds."""

    @patch("feedmind.feed_parser.feedparser.parse")
    def test_parse_atom_feed(self, mock_parse):
        """Test parsing an Atom feed."""
        mock_feed = MagicMock()
        mock_feed.entries = [
            {
                "title": "Atom Article 1",
                "link": "https://example.com/atom1",
                "summary": "Summary of atom article 1",
                "updated": "2026-01-01T00:00:00Z",
                "id": "atom-article1",
            },
        ]
        mock_parse.return_value = mock_feed

        parser = FeedParser()
        entries = parser.parse("https://example.com/atom.xml")

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["title"], "Atom Article 1")


class TestDeduplication(unittest.TestCase):
    """Test duplicate detection."""

    @patch("feedmind.feed_parser.feedparser.parse")
    def test_dedup_detection(self, mock_parse):
        """Test that duplicate entries are detected."""
        mock_feed = MagicMock()
        mock_feed.entries = [
            {
                "title": "Duplicate Article",
                "link": "https://example.com/dup",
                "description": "This article appears twice",
                "published": "2026-01-01T00:00:00Z",
                "id": "dup-1",
            },
            {
                "title": "Duplicate Article",
                "link": "https://example.com/dup",
                "description": "This article appears twice",
                "published": "2026-01-01T00:00:00Z",
                "id": "dup-1",
            },
        ]
        mock_parse.return_value = mock_feed

        parser = FeedParser()
        entries = parser.parse("https://example.com/feed.xml")

        # After deduplication, only one entry should remain
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["id"], "dup-1")


if __name__ == "__main__":
    unittest.main()
