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
