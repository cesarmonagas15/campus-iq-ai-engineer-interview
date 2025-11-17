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
