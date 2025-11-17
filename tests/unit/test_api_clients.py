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
