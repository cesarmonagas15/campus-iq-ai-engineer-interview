"""Database layer for news aggregator"""
import sqlite3
from typing import List, Dict, Any


class Database:
    """SQLite database manager"""

    def __init__(self, connection_string: str = ":memory:"):
        """Initialize database connection

        Args:
            connection_string: SQLite connection string, defaults to in-memory
        """
        self.connection = sqlite3.connect(connection_string)
        self.connection.row_factory = sqlite3.Row  # Enable column access by name
        self._create_schema()

    def _create_schema(self):
        """Create database schema"""
        cursor = self.connection.cursor()

        # News table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                headline TEXT NOT NULL,
                description TEXT,
                url TEXT,
                published_at TEXT NOT NULL,
                source TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Weather table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS weather (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT UNIQUE NOT NULL,
                temperature REAL,
                description TEXT,
                humidity INTEGER,
                fetched_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Stocks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT UNIQUE NOT NULL,
                company_name TEXT,
                price REAL NOT NULL,
                open_price REAL,
                fetched_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # News entities junction table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_entities (
                news_id INTEGER NOT NULL,
                entity_type TEXT NOT NULL,
                entity_value TEXT NOT NULL,
                FOREIGN KEY (news_id) REFERENCES news(id),
                PRIMARY KEY (news_id, entity_type, entity_value)
            )
        """)

        self.connection.commit()

    def insert_news(self, headline: str, description: str, url: str,
                    published_at: str, source: str) -> int:
        """Insert a news article

        Args:
            headline: Article headline
            description: Article description
            url: Article URL
            published_at: Publication timestamp (ISO format)
            source: News source

        Returns:
            ID of inserted article
        """
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO news (headline, description, url, published_at, source)
            VALUES (?, ?, ?, ?, ?)
        """, (headline, description, url, published_at, source))
        self.connection.commit()
        return cursor.lastrowid

    def get_news(self, limit: int = None) -> List[Dict[str, Any]]:
        """Retrieve news articles

        Args:
            limit: Optional limit on number of articles

        Returns:
            List of articles as dictionaries
        """
        cursor = self.connection.cursor()

        query = "SELECT * FROM news ORDER BY published_at DESC"
        if limit:
            query += f" LIMIT {limit}"

        cursor.execute(query)
        rows = cursor.fetchall()

        # Convert to list of dicts
        return [dict(row) for row in rows]

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
