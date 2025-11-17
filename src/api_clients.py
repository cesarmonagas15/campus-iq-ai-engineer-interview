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
