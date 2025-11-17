"""Tests for database layer"""
import sqlite3
from src.database import Database


def test_database_creates_in_memory_connection():
    """Should create in-memory SQLite database"""
    db = Database(":memory:")

    # Verify connection exists
    assert db.connection is not None
    assert isinstance(db.connection, sqlite3.Connection)

    db.close()


def test_database_creates_news_table():
    """Should create news table on initialization"""
    db = Database(":memory:")

    # Query table schema
    cursor = db.connection.cursor()
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='news'
    """)
    result = cursor.fetchone()

    assert result is not None
    assert result[0] == 'news'

    db.close()


def test_insert_news_article():
    """Should insert news article and return ID"""
    db = Database(":memory:")

    news_id = db.insert_news(
        headline="Test Headline",
        description="Test description",
        url="https://example.com/article",
        published_at="2025-11-10T12:00:00Z",
        source="Test Source"
    )

    # Should return an ID
    assert news_id is not None
    assert isinstance(news_id, int)
    assert news_id > 0

    db.close()


def test_get_news_retrieves_inserted_article():
    """Should retrieve news articles from database"""
    db = Database(":memory:")

    # Insert test article
    db.insert_news(
        headline="Test Headline",
        description="Test description",
        url="https://example.com",
        published_at="2025-11-10T12:00:00Z",
        source="Test Source"
    )

    # Retrieve articles
    articles = db.get_news()

    assert len(articles) == 1
    assert articles[0]['headline'] == "Test Headline"
    assert articles[0]['url'] == "https://example.com"

    db.close()


def test_database_creates_weather_and_stocks_tables():
    """Should create weather and stocks tables"""
    db = Database(":memory:")

    cursor = db.connection.cursor()

    # Check weather table
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='weather'
    """)
    assert cursor.fetchone() is not None

    # Check stocks table
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='stocks'
    """)
    assert cursor.fetchone() is not None

    db.close()
