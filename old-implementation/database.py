"""
Database layer for news aggregator application
Handles SQLite database operations
"""
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """SQLite database manager for news, weather, and stock data"""

    def __init__(self, db_path: str = ":memory:"):
        """
        Initialize database connection

        Args:
            db_path: Path to database file, defaults to in-memory database
        """
        # check_same_thread=False allows the connection to be used across threads
        # Safe for our use case since we're only reading after initial population
        self.connection = sqlite3.connect(db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.connection.cursor()
        self._create_tables()

    def _create_tables(self):
        """Create all necessary tables in the database"""

        # News table - stores news articles
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                headline TEXT NOT NULL,
                description TEXT,
                url TEXT,
                published_at TEXT NOT NULL,
                first_location TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Weather table - stores weather data for locations
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS weather (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT UNIQUE NOT NULL,
                temperature REAL,
                feels_like REAL,
                description TEXT,
                humidity INTEGER,
                fetched_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Stocks table - stores stock price data
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS stocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT,
                ticker TEXT UNIQUE NOT NULL,
                price REAL NOT NULL,
                open_price REAL,
                high REAL,
                low REAL,
                volume INTEGER,
                fetched_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # NewsCompanies junction table - links news to stocks
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_companies (
                news_id INTEGER NOT NULL,
                ticker TEXT NOT NULL,
                FOREIGN KEY (news_id) REFERENCES news(id),
                FOREIGN KEY (ticker) REFERENCES stocks(ticker),
                PRIMARY KEY (news_id, ticker)
            )
        """)

        self.connection.commit()

    def insert_news(self, headline: str, description: str, url: str,
                   published_at: str, first_location: Optional[str] = None) -> int:
        """
        Insert a news article into the database

        Args:
            headline: News headline
            description: News description
            url: URL to the article
            published_at: Publication timestamp
            first_location: First location mentioned in the article

        Returns:
            ID of the inserted news article
        """
        self.cursor.execute("""
            INSERT INTO news (headline, description, url, published_at, first_location)
            VALUES (?, ?, ?, ?, ?)
        """, (headline, description, url, published_at, first_location))
        self.connection.commit()
        return self.cursor.lastrowid

    def insert_weather(self, location: str, temperature: float,
                      feels_like: float, description: str, humidity: int) -> int:
        """
        Insert or update weather data for a location

        Args:
            location: Location name
            temperature: Temperature in Celsius
            feels_like: Feels-like temperature
            description: Weather description
            humidity: Humidity percentage

        Returns:
            ID of the inserted/updated weather record
        """
        # Use INSERT OR REPLACE to handle unique constraint
        self.cursor.execute("""
            INSERT OR REPLACE INTO weather
            (location, temperature, feels_like, description, humidity, fetched_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (location, temperature, feels_like, description, humidity,
              datetime.now().isoformat()))
        self.connection.commit()
        return self.cursor.lastrowid

    def insert_stock(self, company: str, ticker: str, price: float,
                    open_price: float = None, high: float = None,
                    low: float = None, volume: int = None) -> int:
        """
        Insert or update stock data

        Args:
            company: Company name
            ticker: Stock ticker symbol
            price: Current/closing price
            open_price: Opening price
            high: High price
            low: Low price
            volume: Trading volume

        Returns:
            ID of the inserted/updated stock record
        """
        self.cursor.execute("""
            INSERT OR REPLACE INTO stocks
            (company, ticker, price, open_price, high, low, volume, fetched_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (company, ticker, price, open_price, high, low, volume,
              datetime.now().isoformat()))
        self.connection.commit()
        return self.cursor.lastrowid

    def link_news_to_company(self, news_id: int, ticker: str):
        """
        Create a link between a news article and a company

        Args:
            news_id: ID of the news article
            ticker: Stock ticker symbol
        """
        self.cursor.execute("""
            INSERT OR IGNORE INTO news_companies (news_id, ticker)
            VALUES (?, ?)
        """, (news_id, ticker))
        self.connection.commit()

    def get_top_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get top N news articles

        Args:
            limit: Number of articles to retrieve

        Returns:
            List of news articles as dictionaries
        """
        self.cursor.execute("""
            SELECT id, headline, description, url, published_at, first_location
            FROM news
            ORDER BY published_at DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_weather_for_location(self, location: str) -> Optional[Dict[str, Any]]:
        """
        Get weather data for a specific location

        Args:
            location: Location name

        Returns:
            Weather data as dictionary, or None if not found
        """
        self.cursor.execute("""
            SELECT location, temperature, feels_like, description,
                   humidity, fetched_at
            FROM weather
            WHERE location = ?
        """, (location,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_stocks_for_news(self, news_id: int) -> List[Dict[str, Any]]:
        """
        Get all stocks mentioned in a news article

        Args:
            news_id: ID of the news article

        Returns:
            List of stock data as dictionaries
        """
        self.cursor.execute("""
            SELECT s.company, s.ticker, s.price, s.open_price,
                   s.high, s.low, s.volume, s.fetched_at
            FROM stocks s
            INNER JOIN news_companies nc ON s.ticker = nc.ticker
            WHERE nc.news_id = ?
        """, (news_id,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_news_with_related_data(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get top news articles with their related weather and stock data

        Args:
            limit: Number of articles to retrieve

        Returns:
            List of news articles with nested weather and stock data
        """
        news_articles = self.get_top_news(limit)

        for article in news_articles:
            # Add weather data if location exists
            if article['first_location']:
                article['weather'] = self.get_weather_for_location(
                    article['first_location']
                )
            else:
                article['weather'] = None

            # Add stock data
            article['stocks'] = self.get_stocks_for_news(article['id'])

        return news_articles

    def close(self):
        """Close database connection"""
        self.connection.close()

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
