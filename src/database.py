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

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
