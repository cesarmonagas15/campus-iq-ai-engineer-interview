# News Aggregator TDD Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a news aggregator that combines news, weather, and stock data using Test-Driven Development.

**Architecture:** 5-layer architecture with entity extraction (pure functions), API clients (with mocks), database layer (single-threaded SQLite), application orchestration (dependency injection), and optional UI layer.

**Tech Stack:** Python 3.13, pytest, SQLite3, requests, python-dotenv

---

## Prerequisites

### Task 0: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `pytest.ini`
- Create: `tests/__init__.py`
- Create: `src/__init__.py`

**Step 1: Create project structure**

```bash
mkdir -p src tests tests/unit tests/integration tests/fixtures
touch src/__init__.py tests/__init__.py
```

**Step 2: Create requirements.txt**

Create `requirements.txt`:
```
pytest==7.4.3
pytest-cov==4.1.0
requests==2.32.5
python-dotenv==1.2.1
```

**Step 3: Create pytest configuration**

Create `pytest.ini`:
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

**Step 4: Install dependencies**

```bash
source venv/bin/activate
pip install -r requirements.txt
```

**Step 5: Verify pytest works**

```bash
pytest --version
```
Expected: `pytest 7.4.3`

**Step 6: Commit**

```bash
git add requirements.txt pytest.ini src/ tests/
git commit -m "chore: setup project structure and testing framework"
```

---

## Phase 1: Entity Extraction (Pure Functions)

### Task 1.1: Extract Single Location - Happy Path

**Files:**
- Create: `src/entity_extraction.py`
- Create: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing test**

Create `tests/unit/test_entity_extraction.py`:
```python
"""Tests for entity extraction from news text"""
from src.entity_extraction import extract_locations


def test_extract_single_location_from_simple_text():
    """Should find 'New York' in simple sentence"""
    text = "Breaking news in New York today"
    result = extract_locations(text)
    assert result == ["New York"]
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_single_location_from_simple_text -v
```
Expected: FAIL with `ModuleNotFoundError: No module named 'src.entity_extraction'`

**Step 3: Write minimal implementation**

Create `src/entity_extraction.py`:
```python
"""Entity extraction functions for news text"""
from typing import List
import re


# Known locations to match
LOCATIONS = {
    'new york', 'los angeles', 'chicago', 'houston', 'san francisco',
    'seattle', 'boston', 'miami', 'washington', 'london', 'paris',
    'tokyo', 'berlin', 'sydney', 'toronto'
}


def extract_locations(text: str) -> List[str]:
    """Extract location names from text

    Args:
        text: Input text to search

    Returns:
        List of location names found (title case)
    """
    if not text:
        return []

    text_lower = text.lower()
    found = []

    for location in LOCATIONS:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(location) + r'\b'
        if re.search(pattern, text_lower):
            # Return title case
            found.append(location.title())

    return found
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_single_location_from_simple_text -v
```
Expected: PASS (1 passed)

**Step 5: Commit**

```bash
git add src/entity_extraction.py tests/unit/test_entity_extraction.py
git commit -m "feat: add basic location extraction with single location test"
```

---

### Task 1.2: Extract No Locations - Edge Case

**Files:**
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_entity_extraction.py`:
```python
def test_extract_locations_returns_empty_when_none_found():
    """Should return empty list when no locations in text"""
    text = "This article has no locations mentioned"
    result = extract_locations(text)
    assert result == []
```

**Step 2: Run test to verify current behavior**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_locations_returns_empty_when_none_found -v
```
Expected: PASS (implementation already handles this)

**Step 3: Commit**

```bash
git add tests/unit/test_entity_extraction.py
git commit -m "test: verify empty list returned when no locations found"
```

---

### Task 1.3: Extract Multiple Locations

**Files:**
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_entity_extraction.py`:
```python
def test_extract_multiple_locations():
    """Should find multiple locations in text"""
    text = "Flights from New York to London were delayed"
    result = extract_locations(text)
    assert set(result) == {"New York", "London"}
```

**Step 2: Run test to verify it passes**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_multiple_locations -v
```
Expected: PASS (implementation already supports this)

**Step 3: Commit**

```bash
git add tests/unit/test_entity_extraction.py
git commit -m "test: verify multiple locations can be extracted"
```

---

### Task 1.4: Handle Case Insensitivity

**Files:**
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_entity_extraction.py`:
```python
def test_extract_locations_case_insensitive():
    """Should find locations regardless of case"""
    text = "Breaking news in NEW YORK and new york"
    result = extract_locations(text)
    # Should normalize to title case
    assert result == ["New York"]
```

**Step 2: Run test to verify current behavior**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_locations_case_insensitive -v
```
Expected: FAIL (currently returns ["New York", "New York"] - duplicate)

**Step 3: Fix implementation to deduplicate**

Modify `src/entity_extraction.py`:
```python
def extract_locations(text: str) -> List[str]:
    """Extract location names from text

    Args:
        text: Input text to search

    Returns:
        List of unique location names found (title case)
    """
    if not text:
        return []

    text_lower = text.lower()
    found = set()  # Use set to deduplicate

    for location in LOCATIONS:
        pattern = r'\b' + re.escape(location) + r'\b'
        if re.search(pattern, text_lower):
            found.add(location.title())

    return list(found)  # Convert back to list
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_locations_case_insensitive -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/entity_extraction.py tests/unit/test_entity_extraction.py
git commit -m "fix: deduplicate locations in extraction results"
```

---

### Task 1.5: Handle Empty/None Input

**Files:**
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing tests**

Add to `tests/unit/test_entity_extraction.py`:
```python
def test_extract_locations_handles_empty_string():
    """Should return empty list for empty string"""
    result = extract_locations("")
    assert result == []


def test_extract_locations_handles_none():
    """Should return empty list for None input"""
    result = extract_locations(None)
    assert result == []
```

**Step 2: Run tests to verify behavior**

```bash
pytest tests/unit/test_entity_extraction.py -k "empty_string or handles_none" -v
```
Expected: empty_string PASS, handles_none FAIL (None not handled)

**Step 3: Fix implementation to handle None**

Modify `src/entity_extraction.py`:
```python
def extract_locations(text: str) -> List[str]:
    """Extract location names from text

    Args:
        text: Input text to search (can be None)

    Returns:
        List of unique location names found (title case)
    """
    if not text:  # Handles None, empty string, etc.
        return []

    text_lower = text.lower()
    found = set()

    for location in LOCATIONS:
        pattern = r'\b' + re.escape(location) + r'\b'
        if re.search(pattern, text_lower):
            found.add(location.title())

    return list(found)
```

**Step 4: Run tests to verify they pass**

```bash
pytest tests/unit/test_entity_extraction.py -v
```
Expected: All tests PASS

**Step 5: Commit**

```bash
git add src/entity_extraction.py tests/unit/test_entity_extraction.py
git commit -m "fix: handle None input in location extraction"
```

---

### Task 1.6: Company Extraction - Basic Test

**Files:**
- Modify: `src/entity_extraction.py`
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_entity_extraction.py`:
```python
from src.entity_extraction import extract_companies


def test_extract_single_company():
    """Should find Apple and return ticker AAPL"""
    text = "Apple stock hits new high"
    result = extract_companies(text)
    assert result == ["AAPL"]
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_single_company -v
```
Expected: FAIL with `ImportError: cannot import name 'extract_companies'`

**Step 3: Write minimal implementation**

Add to `src/entity_extraction.py`:
```python
# Company name to ticker mapping
COMPANY_TICKERS = {
    'apple': 'AAPL',
    'microsoft': 'MSFT',
    'amazon': 'AMZN',
    'google': 'GOOGL',
    'meta': 'META',
    'facebook': 'META',
    'tesla': 'TSLA',
    'netflix': 'NFLX',
    'nvidia': 'NVDA',
}


def extract_companies(text: str) -> List[str]:
    """Extract company ticker symbols from text

    Args:
        text: Input text to search

    Returns:
        List of unique ticker symbols found
    """
    if not text:
        return []

    text_lower = text.lower()
    found = set()

    for company, ticker in COMPANY_TICKERS.items():
        pattern = r'\b' + re.escape(company) + r'\b'
        if re.search(pattern, text_lower):
            found.add(ticker)

    return list(found)
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_single_company -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/entity_extraction.py tests/unit/test_entity_extraction.py
git commit -m "feat: add company extraction with ticker mapping"
```

---

### Task 1.7: Company Extraction - Edge Cases

**Files:**
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write tests for edge cases**

Add to `tests/unit/test_entity_extraction.py`:
```python
def test_extract_companies_returns_empty_when_none_found():
    """Should return empty list when no companies mentioned"""
    text = "The weather is nice today"
    result = extract_companies(text)
    assert result == []


def test_extract_companies_handles_multiple():
    """Should find multiple companies"""
    text = "Apple and Microsoft compete with Google"
    result = extract_companies(text)
    assert set(result) == {"AAPL", "MSFT", "GOOGL"}


def test_extract_companies_deduplicates():
    """Should deduplicate when same company mentioned twice"""
    text = "Apple launches new Apple product"
    result = extract_companies(text)
    assert result == ["AAPL"]
```

**Step 2: Run tests to verify they pass**

```bash
pytest tests/unit/test_entity_extraction.py -k "companies" -v
```
Expected: All tests PASS (implementation already handles these)

**Step 3: Commit**

```bash
git add tests/unit/test_entity_extraction.py
git commit -m "test: add edge cases for company extraction"
```

---

### Task 1.8: Combined Entity Extraction Function

**Files:**
- Modify: `src/entity_extraction.py`
- Modify: `tests/unit/test_entity_extraction.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_entity_extraction.py`:
```python
from src.entity_extraction import extract_entities


def test_extract_entities_combines_locations_and_companies():
    """Should extract both locations and companies from text"""
    text = "Apple opens new store in New York"
    result = extract_entities(text)

    assert result['locations'] == ["New York"]
    assert result['companies'] == ["AAPL"]
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_entities_combines_locations_and_companies -v
```
Expected: FAIL with `ImportError: cannot import name 'extract_entities'`

**Step 3: Write implementation**

Add to `src/entity_extraction.py`:
```python
from typing import Dict


def extract_entities(text: str) -> Dict[str, List[str]]:
    """Extract both locations and companies from text

    Args:
        text: Input text to search

    Returns:
        Dict with 'locations' and 'companies' keys
    """
    return {
        'locations': extract_locations(text),
        'companies': extract_companies(text)
    }
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_entity_extraction.py::test_extract_entities_combines_locations_and_companies -v
```
Expected: PASS

**Step 5: Run all entity extraction tests**

```bash
pytest tests/unit/test_entity_extraction.py -v
```
Expected: All tests PASS

**Step 6: Commit**

```bash
git add src/entity_extraction.py tests/unit/test_entity_extraction.py
git commit -m "feat: add combined entity extraction function"
```

---

## Phase 2: Database Layer

### Task 2.1: Database Connection - In-Memory

**Files:**
- Create: `src/database.py`
- Create: `tests/unit/test_database.py`

**Step 1: Write the failing test**

Create `tests/unit/test_database.py`:
```python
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
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_database.py::test_database_creates_in_memory_connection -v
```
Expected: FAIL with `ModuleNotFoundError`

**Step 3: Write minimal implementation**

Create `src/database.py`:
```python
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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_database.py::test_database_creates_in_memory_connection -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/database.py tests/unit/test_database.py
git commit -m "feat: add database class with in-memory connection"
```

---

### Task 2.2: Database Schema - News Table

**Files:**
- Modify: `src/database.py`
- Modify: `tests/unit/test_database.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_database.py`:
```python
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
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_database.py::test_database_creates_news_table -v
```
Expected: FAIL (table doesn't exist)

**Step 3: Add schema creation**

Modify `src/database.py`:
```python
class Database:
    """SQLite database manager"""

    def __init__(self, connection_string: str = ":memory:"):
        """Initialize database connection

        Args:
            connection_string: SQLite connection string, defaults to in-memory
        """
        self.connection = sqlite3.connect(connection_string)
        self.connection.row_factory = sqlite3.Row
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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_database.py::test_database_creates_news_table -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/database.py tests/unit/test_database.py
git commit -m "feat: add news table schema creation"
```

---

### Task 2.3: Insert News Article

**Files:**
- Modify: `src/database.py`
- Modify: `tests/unit/test_database.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_database.py`:
```python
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
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_database.py::test_insert_news_article -v
```
Expected: FAIL with `AttributeError: 'Database' object has no attribute 'insert_news'`

**Step 3: Write implementation**

Add to `src/database.py`:
```python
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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_database.py::test_insert_news_article -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/database.py tests/unit/test_database.py
git commit -m "feat: add insert_news method"
```

---

### Task 2.4: Retrieve News Articles

**Files:**
- Modify: `src/database.py`
- Modify: `tests/unit/test_database.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_database.py`:
```python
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
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_database.py::test_get_news_retrieves_inserted_article -v
```
Expected: FAIL with `AttributeError: 'Database' object has no attribute 'get_news'`

**Step 3: Write implementation**

Add to `src/database.py`:
```python
from typing import List, Dict, Any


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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_database.py::test_get_news_retrieves_inserted_article -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/database.py tests/unit/test_database.py
git commit -m "feat: add get_news method to retrieve articles"
```

---

### Task 2.5: Weather and Stocks Tables

**Files:**
- Modify: `src/database.py`
- Modify: `tests/unit/test_database.py`

**Step 1: Write the failing test**

Add to `tests/unit/test_database.py`:
```python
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
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_database.py::test_database_creates_weather_and_stocks_tables -v
```
Expected: FAIL (tables don't exist)

**Step 3: Add table schemas**

Modify `src/database.py` `_create_schema` method:
```python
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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_database.py::test_database_creates_weather_and_stocks_tables -v
```
Expected: PASS

**Step 5: Run all database tests**

```bash
pytest tests/unit/test_database.py -v
```
Expected: All tests PASS

**Step 6: Commit**

```bash
git add src/database.py tests/unit/test_database.py
git commit -m "feat: add weather, stocks, and news_entities tables"
```

---

## Phase 3: API Clients

### Task 3.1: NewsAPI Integration Test

**Files:**
- Create: `src/api_clients.py`
- Create: `tests/integration/test_newsapi_integration.py`

**Step 1: Write integration test**

Create `tests/integration/test_newsapi_integration.py`:
```python
"""Integration test for NewsAPI - hits real API"""
import os
import pytest
from dotenv import load_dotenv
from src.api_clients import NewsAPIClient


# Load environment variables
load_dotenv()


@pytest.mark.integration
def test_newsapi_fetch_articles_integration():
    """Integration test - verify NewsAPI contract understanding

    This test hits the REAL NewsAPI to validate our understanding
    of the API contract. Run once to verify, then use mocks for speed.
    """
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        pytest.skip("NEWS_API_KEY not set in environment")

    client = NewsAPIClient(api_key)
    articles = client.fetch_articles(
        from_date="2025-11-09",
        to_date="2025-11-10"
    )

    # Verify we get articles
    assert isinstance(articles, list)
    assert len(articles) > 0

    # Verify article structure
    article = articles[0]
    assert 'title' in article
    assert 'url' in article
    assert 'publishedAt' in article

    # Verify date format
    assert 'T' in article['publishedAt']  # ISO format
```

**Step 2: Write minimal client implementation**

Create `src/api_clients.py`:
```python
"""API client wrappers for external services"""
import requests
from typing import List, Dict, Any


class APIClientError(Exception):
    """Base exception for API client errors"""
    pass


class NewsAPIClient:
    """Client for NewsAPI"""

    BASE_URL = "https://newsapi.org/v2/everything"

    def __init__(self, api_key: str):
        """Initialize NewsAPI client

        Args:
            api_key: NewsAPI key
        """
        self.api_key = api_key

    def fetch_articles(self, from_date: str, to_date: str,
                      count: int = 10) -> List[Dict[str, Any]]:
        """Fetch news articles for date range

        Args:
            from_date: Start date (YYYY-MM-DD)
            to_date: End date (YYYY-MM-DD)
            count: Number of articles to fetch

        Returns:
            List of article dictionaries

        Raises:
            APIClientError: If API request fails
        """
        params = {
            'apiKey': self.api_key,
            'from': from_date,
            'to': to_date,
            'q': 'news OR technology OR business',  # Required query
            'language': 'en',
            'sortBy': 'publishedAt',
            'pageSize': count
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('status') != 'ok':
                raise APIClientError(f"NewsAPI error: {data.get('message')}")

            return data.get('articles', [])

        except requests.RequestException as e:
            raise APIClientError(f"Failed to fetch news: {str(e)}") from e
```

**Step 3: Run integration test**

```bash
pytest tests/integration/test_newsapi_integration.py -v -m integration
```
Expected: PASS (hits real API)

**Step 4: Commit**

```bash
git add src/api_clients.py tests/integration/test_newsapi_integration.py
git commit -m "feat: add NewsAPI client with integration test"
```

---

### Task 3.2: NewsAPI Unit Tests with Mocks

**Files:**
- Create: `tests/unit/test_api_clients.py`
- Create: `tests/fixtures/sample_news_response.json`

**Step 1: Create sample response fixture**

Create `tests/fixtures/sample_news_response.json`:
```json
{
  "status": "ok",
  "articles": [
    {
      "title": "Sample News Article",
      "description": "This is a test article",
      "url": "https://example.com/article",
      "publishedAt": "2025-11-10T12:00:00Z",
      "source": {"name": "Test Source"}
    }
  ]
}
```

**Step 2: Write unit tests with mocks**

Create `tests/unit/test_api_clients.py`:
```python
"""Unit tests for API clients using mocks"""
import json
import pytest
from unittest.mock import Mock, patch
from src.api_clients import NewsAPIClient, APIClientError


def load_fixture(filename):
    """Load test fixture"""
    with open(f'tests/fixtures/{filename}') as f:
        return json.load(f)


def test_newsapi_fetch_articles_returns_articles():
    """Should return articles from successful API response"""
    client = NewsAPIClient("test_key")

    with patch('requests.get') as mock_get:
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = load_fixture('sample_news_response.json')
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        articles = client.fetch_articles("2025-11-10", "2025-11-10")

        assert len(articles) == 1
        assert articles[0]['title'] == "Sample News Article"


def test_newsapi_fetch_articles_raises_on_api_error():
    """Should raise APIClientError when API returns error status"""
    client = NewsAPIClient("test_key")

    with patch('requests.get') as mock_get:
        # Mock error response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'error',
            'message': 'Invalid API key'
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        with pytest.raises(APIClientError, match="Invalid API key"):
            client.fetch_articles("2025-11-10", "2025-11-10")


def test_newsapi_fetch_articles_handles_empty_response():
    """Should return empty list when no articles found"""
    client = NewsAPIClient("test_key")

    with patch('requests.get') as mock_get:
        # Mock empty response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'ok',
            'articles': []
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        articles = client.fetch_articles("2025-11-10", "2025-11-10")

        assert articles == []
```

**Step 3: Run unit tests**

```bash
pytest tests/unit/test_api_clients.py -v
```
Expected: All tests PASS

**Step 4: Commit**

```bash
git add tests/unit/test_api_clients.py tests/fixtures/
git commit -m "test: add unit tests for NewsAPI client with mocks"
```

---

## Phase 4: Application Orchestration

### Task 4.1: NewsAggregator Class Setup

**Files:**
- Create: `src/aggregator.py`
- Create: `tests/unit/test_aggregator.py`

**Step 1: Write failing test**

Create `tests/unit/test_aggregator.py`:
```python
"""Tests for NewsAggregator application logic"""
from unittest.mock import Mock
from src.aggregator import NewsAggregator
from src.database import Database


def test_aggregator_initializes_with_dependencies():
    """Should initialize with injected dependencies"""
    mock_news_client = Mock()
    mock_weather_client = Mock()
    mock_stock_client = Mock()
    mock_db = Mock()

    aggregator = NewsAggregator(
        news_client=mock_news_client,
        weather_client=mock_weather_client,
        stock_client=mock_stock_client,
        database=mock_db
    )

    assert aggregator.news_client is mock_news_client
    assert aggregator.weather_client is mock_weather_client
    assert aggregator.stock_client is mock_stock_client
    assert aggregator.database is mock_db
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_aggregator.py::test_aggregator_initializes_with_dependencies -v
```
Expected: FAIL with `ModuleNotFoundError`

**Step 3: Write minimal implementation**

Create `src/aggregator.py`:
```python
"""Application orchestration - combines all layers"""


class NewsAggregator:
    """Main application class that orchestrates data fetching"""

    def __init__(self, news_client, weather_client, stock_client, database):
        """Initialize aggregator with dependencies

        Args:
            news_client: NewsAPI client
            weather_client: Weather API client
            stock_client: Stock API client
            database: Database instance
        """
        self.news_client = news_client
        self.weather_client = weather_client
        self.stock_client = stock_client
        self.database = database
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_aggregator.py::test_aggregator_initializes_with_dependencies -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/aggregator.py tests/unit/test_aggregator.py
git commit -m "feat: add NewsAggregator class with dependency injection"
```

---

## Stopping Point

**This plan continues with:**
- Task 4.2-4.7: NewsAggregator orchestration methods
- Phase 5: Error handling test scenarios
- Phase 6: Optional UI layer

**Total estimated tasks:** ~30 tasks

**Estimated time:** 2-3 days following TDD strictly

---

## Key Takeaways from This Plan

1. **Every feature starts with a test** - RED-GREEN-REFACTOR
2. **Small commits** - Each test + implementation is committed separately
3. **Run tests constantly** - Verify failure, then verify success
4. **Build in layers** - Pure functions → Database → APIs → Orchestration → UI
5. **Mocks for speed** - Integration tests validate contracts, unit tests use mocks

This approach prevents:
- ❌ Threading issues (designed out)
- ❌ API surprises (validated upfront)
- ❌ Untested code (every line has a test)
- ❌ Refactoring fear (tests catch breakage)
