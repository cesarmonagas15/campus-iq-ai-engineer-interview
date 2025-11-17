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
