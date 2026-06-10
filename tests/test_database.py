"""Tests for the database module."""

import os
import sqlite3
import tempfile
import unittest

from feedmind.database import Database


class TestDatabaseInit(unittest.TestCase):
    """Test database initialization."""

    def test_init_with_tempfile(self):
        """Test database initializes and creates tables."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name
        try:
            db = Database(db_path)
            self.assertIsNotNone(db)
            # Verify the database file was created
            self.assertTrue(os.path.exists(db_path))
            db.close()
        finally:
            os.unlink(db_path)

    def test_init_creates_tables(self):
        """Test that initialization creates the expected tables."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name
        try:
            db = Database(db_path)
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {row[0] for row in cursor.fetchall()}
            conn.close()
            db.close()
            self.assertIn("feeds", tables)
            self.assertIn("articles", tables)
        finally:
            os.unlink(db_path)


class TestFeedOperations(unittest.TestCase):
    """Test feed add/delete operations."""

    def setUp(self):
        """Create a temporary database for each test."""
        self.tmp_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.tmp_fd)
        self.db = Database(self.db_path)

    def tearDown(self):
        """Clean up temporary database."""
        self.db.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_add_feed(self):
        """Test adding a new feed."""
        feed_id = self.db.add_feed(
            title="Test Feed",
            url="https://example.com/feed.xml",
        )
        self.assertIsNotNone(feed_id)

    def test_delete_feed(self):
        """Test deleting a feed."""
        feed_id = self.db.add_feed(
            title="Feed to Delete",
            url="https://example.com/delete.xml",
        )
        self.db.delete_feed(feed_id)
        # Verify feed is removed
        feeds = self.db.get_feeds()
        self.assertEqual(len(feeds), 0)

    def test_add_duplicate_feed(self):
        """Test that adding a duplicate feed URL is handled."""
        self.db.add_feed(title="First", url="https://example.com/dup.xml")
        # Adding the same URL again should not create a duplicate
        self.db.add_feed(title="Second", url="https://example.com/dup.xml")
        feeds = self.db.get_feeds()
        self.assertEqual(len(feeds), 1)


class TestArticleOperations(unittest.TestCase):
    """Test article add/query operations."""

    def setUp(self):
        """Create a temporary database for each test."""
        self.tmp_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.tmp_fd)
        self.db = Database(self.db_path)

    def tearDown(self):
        """Clean up temporary database."""
        self.db.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_add_and_query_article(self):
        """Test adding an article and querying it."""
        self.db.add_feed(title="Test Feed", url="https://example.com/feed.xml")
        article_id = self.db.add_article(
            feed_url="https://example.com/feed.xml",
            title="Test Article",
            url="https://example.com/article1",
            content="Article content here",
        )
        self.assertIsNotNone(article_id)

        articles = self.db.get_articles()
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["title"], "Test Article")

    def test_query_empty_articles(self):
        """Test querying articles when none exist."""
        articles = self.db.get_articles()
        self.assertEqual(len(articles), 0)


class TestFullTextSearch(unittest.TestCase):
    """Test full-text search functionality."""

    def setUp(self):
        """Create a temporary database for each test."""
        self.tmp_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.tmp_fd)
        self.db = Database(self.db_path)

    def tearDown(self):
        """Clean up temporary database."""
        self.db.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_search_articles(self):
        """Test full-text search across articles."""
        self.db.add_feed(title="Tech Feed", url="https://example.com/tech.xml")
        self.db.add_article(
            feed_url="https://example.com/tech.xml",
            title="Python 3.12 Released",
            url="https://example.com/python312",
            content="Python 3.12 brings new features and performance improvements.",
        )
        self.db.add_article(
            feed_url="https://example.com/tech.xml",
            title="Rust 2.0 Announced",
            url="https://example.com/rust20",
            content="Rust 2.0 introduces major changes to the language.",
        )

        results = self.db.search("Python")
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "Python 3.12 Released")

    def test_search_no_results(self):
        """Test search returns empty when no matches."""
        self.db.add_feed(title="News Feed", url="https://example.com/news.xml")
        self.db.add_article(
            feed_url="https://example.com/news.xml",
            title="World News",
            url="https://example.com/world",
            content="Latest world news updates.",
        )

        results = self.db.search("quantum computing")
        self.assertEqual(len(results), 0)


if __name__ == "__main__":
    unittest.main()
