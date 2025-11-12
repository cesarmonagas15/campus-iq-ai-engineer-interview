# News Aggregator - TDD Design Document

**Date:** 2025-11-11
**Purpose:** Learning demonstration - showcase TDD and structured development
**Scope:** Full feature set from original implementation, rebuilt properly

---

## 1. Architecture Overview

### Layered Architecture

**Layer 1: API Clients** (External interface)
- Thin wrappers around NewsAPI, OpenWeatherMap, Tiingo
- Return plain Python dicts/lists
- ONE integration test per API to validate contract understanding
- All other tests use mocked responses

**Layer 2: Core Domain** (Business logic - zero external dependencies)
- Entity extraction (text → locations/companies)
- Data aggregation logic
- Date filtering
- 100% unit tested, no mocks needed

**Layer 3: Data Layer** (Persistence)
- SQLite with single synchronous connection
- In-memory database for tests
- No threading complexity

**Layer 4: Application** (Orchestration)
- Composes all layers via dependency injection
- Contains integration tests
- Error handling and graceful degradation

**Layer 5: UI** (Presentation - added last)
- Streamlit or CLI
- Minimal logic
- Optional for demo

---

## 2. TDD Workflow

### RED-GREEN-REFACTOR Cycle

For every feature:
1. **RED** - Write failing test defining behavior
2. **GREEN** - Write minimal code to pass test
3. **REFACTOR** - Improve code while keeping tests green

### Development Order

**Phase 1: Entity Extraction** (No dependencies)
- Pure functions
- ~10-15 tests for edge cases
- Demonstrates focused TDD

**Phase 2: Database Layer**
- All tests use `:memory:`
- Test CRUD operations, relationships, queries

**Phase 3: API Clients**
- 1 integration test each (real API)
- Unit tests with mocks for everything else

**Phase 4: Application Orchestration**
- Mock dependencies
- Integration tests
- Error handling scenarios

**Phase 5: UI** (Optional)
- Add after core is fully tested
- Minimal logic in UI layer

---

## 3. Data Flow

```
User Request (date range)
    ↓
Application Layer
    ↓
NewsAPI Client → Parse & Extract Entities → Store in DB
    ↓
For each location/company found:
    ├─→ Weather API Client → Store in DB
    └─→ Stock API Client → Store in DB
    ↓
Retrieve & Combine Data from DB
    ↓
Return to User
```

---

## 4. Error Handling Strategy

**All error scenarios defined by tests FIRST:**

### 1. API Failures
- Test: `test_continues_when_weather_api_fails()`
- Behavior: Log error, continue with other data, mark unavailable

### 2. Invalid API Keys
- Test: `test_raises_clear_error_for_invalid_api_key()`
- Behavior: Raise `ConfigurationError` at startup

### 3. No Results
- Test: `test_returns_empty_list_when_no_news_for_date()`
- Behavior: Return `[]` - valid response

### 4. Rate Limits
- Test: `test_handles_rate_limit_response()`
- Behavior: Return partial data + warning

### 5. Malformed API Responses
- Test: `test_handles_missing_required_fields()`
- Behavior: Skip malformed items, log warning, continue

### 6. Entity Extraction Returns Nothing
- Test: `test_handles_news_with_no_entities()`
- Behavior: Still show news, mark weather/stocks as N/A

### 7. Date Validation
- Test: `test_rejects_future_dates()`, `test_limits_historical_range()`
- Behavior: Raise `ValidationError` before calling APIs

---

## 5. Database Schema

```sql
News:
  - id (PK)
  - headline (text)
  - description (text)
  - url (text)
  - published_at (ISO datetime string)
  - source (text)
  - created_at (timestamp)

Weather:
  - id (PK)
  - location (text, UNIQUE)
  - temperature (float)
  - description (text)
  - humidity (integer)
  - fetched_at (timestamp)

Stocks:
  - id (PK)
  - ticker (text, UNIQUE)
  - company_name (text)
  - price (float)
  - open_price (float)
  - fetched_at (timestamp)

NewsEntities (junction):
  - news_id (FK)
  - entity_type (enum: 'location' | 'company')
  - entity_value (text)
  - PRIMARY KEY (news_id, entity_type, entity_value)
```

### Key Decisions

1. **Single Connection** - All operations synchronous (no threading issues)
2. **Separate Entities Table** - Track what was extracted, enable queries
3. **Unique Constraints** - Use INSERT OR REPLACE for idempotency
4. **ISO Datetime** - Easier to test/debug than Unix timestamps

---

## 6. Component Interfaces

### API Clients

```python
class NewsAPIClient:
    def fetch_articles(self, from_date: str, to_date: str) -> List[dict]:
        """Returns list of article dicts"""

class WeatherAPIClient:
    def fetch_weather(self, location: str) -> Optional[dict]:
        """Returns weather dict or None"""

class StockAPIClient:
    def fetch_stock(self, ticker: str) -> Optional[dict]:
        """Returns stock dict or None"""
```

### Entity Extraction

```python
def extract_locations(text: str) -> List[str]:
    """Returns list of location names found in text"""

def extract_companies(text: str) -> List[str]:
    """Returns list of company tickers found in text"""
```

### Database

```python
class Database:
    def __init__(self, connection_string: str = ":memory:"):
        """Use :memory: for tests, file path for production"""
```

### Application

```python
class NewsAggregator:
    def __init__(self, news_client, weather_client, stock_client, database):
        """All dependencies injected - easy to mock"""
```

---

## 7. Testing Structure

```
tests/
├── unit/                       # Fast, no external dependencies
│   ├── test_entity_extraction.py
│   ├── test_database.py
│   └── test_aggregator_logic.py
├── integration/                # Hit real APIs (1 test per API)
│   ├── test_newsapi_integration.py
│   ├── test_weather_integration.py
│   └── test_stock_integration.py
└── fixtures/                   # Shared test data
    ├── sample_news.json
    ├── sample_weather.json
    └── sample_stocks.json
```

---

## 8. Success Criteria

### Process Metrics
- ✅ Every function has tests written BEFORE implementation
- ✅ All tests pass before moving to next phase
- ✅ Test suite runs in <5 seconds
- ✅ Can refactor confidently (tests catch breakage)

### Quality Metrics
- ✅ No bugs discovered during manual testing (tests caught first)
- ✅ 100% coverage on core business logic
- ✅ All error scenarios have tests

### Learning Demonstration
- ✅ Show test output from each phase
- ✅ Compare to old implementation (same features, zero bugs)
- ✅ Demonstrate refactoring with safety net

---

## 9. What's Different from Old Implementation

| Aspect | Old (Ad-Hoc) | New (TDD) |
|--------|--------------|-----------|
| **Development** | Write code → find bugs | Write tests → write code |
| **Threading** | Discovered at runtime | Designed upfront to avoid |
| **API Issues** | Trial and error | Integration test validates |
| **Entity Extraction** | Untested | 15+ test cases |
| **Error Handling** | Reactive fixes | Test-defined behavior |
| **Confidence** | Hope it works | Proven by tests |
| **Refactoring** | Scary | Safe |

---

## 10. Implementation Timeline

**Phase 1 (Day 1): Entity Extraction**
- Hours 1-2: Write tests
- Hours 3-4: Implement to pass tests
- Success: 100% coverage, handles edge cases

**Phase 2 (Day 1-2): Database Layer**
- Hours 5-6: Write tests
- Hours 7-8: Implement
- Success: All operations tested

**Phase 3 (Day 2): API Clients**
- Hours 9-10: Integration tests + mocked tests
- Hours 11-12: Implement
- Success: Fast test suite, confident in contracts

**Phase 4 (Day 2-3): Application**
- Hours 13-15: Integration + error handling tests
- Hours 16-18: Implement
- Success: All flows tested

**Phase 5 (Day 3 - Optional): UI**
- Hours 19-20: Add Streamlit/CLI
- Success: Works end-to-end

---

## 11. Key Learnings Applied

From `old-implementation/ABOUT.md`:

1. ✅ **Threading** - Avoided by design (single connection)
2. ✅ **API Discovery** - Integration test upfront
3. ✅ **Date Coverage** - Designed in from start
4. ✅ **Entity Validation** - Test-first ensures correctness
5. ✅ **Error Handling** - Every scenario has test

---

## Appendix: Pattern Matching for Entity Extraction

**Approach:** Test-first pattern matching against curated lists

**Why:** Simple, predictable, fully testable for demo purposes

**Implementation:** Regular expressions with word boundaries against:
- ~50 common US/world cities
- ~60 major publicly-traded companies → ticker mapping

**Tests Define:**
- Positive cases (finds "New York" in "Breaking news in New York")
- Negative cases (doesn't match "york" in "Yorkshire")
- Edge cases (handles punctuation, case sensitivity)
- No matches (returns empty list gracefully)
