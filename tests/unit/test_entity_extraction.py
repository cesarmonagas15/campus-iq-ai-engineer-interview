"""Tests for entity extraction from news text"""
from src.entity_extraction import extract_locations


def test_extract_single_location_from_simple_text():
    """Should find 'New York' in simple sentence"""
    text = "Breaking news in New York today"
    result = extract_locations(text)
    assert result == ["New York"]
