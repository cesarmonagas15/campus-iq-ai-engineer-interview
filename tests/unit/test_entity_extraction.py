"""Tests for entity extraction from news text"""
from src.entity_extraction import extract_locations, extract_companies, extract_entities


def test_extract_single_location_from_simple_text():
    """Should find 'New York' in simple sentence"""
    text = "Breaking news in New York today"
    result = extract_locations(text)
    assert result == ["New York"]


def test_extract_locations_returns_empty_when_none_found():
    """Should return empty list when no locations in text"""
    text = "This article has no locations mentioned"
    result = extract_locations(text)
    assert result == []


def test_extract_multiple_locations():
    """Should find multiple locations in text"""
    text = "Flights from New York to London were delayed"
    result = extract_locations(text)
    assert set(result) == {"New York", "London"}


def test_extract_locations_case_insensitive():
    """Should find locations regardless of case"""
    text = "Breaking news in NEW YORK and new york"
    result = extract_locations(text)
    # Should normalize to title case and deduplicate
    assert result == ["New York"]


def test_extract_locations_handles_empty_string():
    """Should return empty list for empty string"""
    result = extract_locations("")
    assert result == []


def test_extract_locations_handles_none():
    """Should return empty list for None input"""
    result = extract_locations(None)
    assert result == []


def test_extract_single_company():
    """Should find Apple and return ticker AAPL"""
    text = "Apple stock hits new high"
    result = extract_companies(text)
    assert result == ["AAPL"]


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


def test_extract_entities_combines_locations_and_companies():
    """Should extract both locations and companies from text"""
    text = "Apple opens new store in New York"
    result = extract_entities(text)

    assert result['locations'] == ["New York"]
    assert result['companies'] == ["AAPL"]
