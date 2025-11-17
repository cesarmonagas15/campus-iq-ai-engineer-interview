"""Database layer for news aggregator"""
import sqlite3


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

        self.connection.commit()

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
