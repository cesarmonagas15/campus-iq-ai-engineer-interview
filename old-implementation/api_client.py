"""
API client module for fetching data from NewsAPI, OpenWeatherMap, and Tiingo
"""
import os
from typing import List, Dict, Any, Optional

from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# API Keys
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
TIINGO_API_KEY = os.getenv("TIINGO_API_KEY")

# API Endpoints
NEWS_API_TOP_HEADLINES_URL = "https://newsapi.org/v2/top-headlines"
NEWS_API_EVERYTHING_URL = "https://newsapi.org/v2/everything"
WEATHER_API_URL = "http://api.openweathermap.org/data/2.5/weather"
TIINGO_API_URL = "https://api.tiingo.com/tiingo/daily"

# Request timeout (seconds)
REQUEST_TIMEOUT = 10


class APIClientError(Exception):
    """Custom exception for API client errors"""
    pass


class NewsAPIClient:
    """Client for fetching news from NewsAPI"""

    @staticmethod
    def fetch_top_headlines(count: int = 10, country: str = "us") -> List[Dict[str, Any]]:
        """
        Fetch top news headlines

        Args:
            count: Number of articles to fetch
            country: Country code for news

        Returns:
            List of article dictionaries

        Raises:
            APIClientError: If the API request fails
        """
        try:
            params = {
                "apiKey": NEWS_API_KEY,
                "country": country,
                "pageSize": count
            }

            response = requests.get(NEWS_API_TOP_HEADLINES_URL, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()

            if data.get('status') != 'ok':
                raise APIClientError(f"NewsAPI error: {data.get('message', 'Unknown error')}")

            return data.get('articles', [])

        except requests.RequestException as e:
            raise APIClientError(f"Failed to fetch news: {str(e)}") from e

    @staticmethod
    def fetch_news_by_date(from_date: str, to_date: str = None, count: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch news articles for a specific date range

        Args:
            from_date: Start date in ISO format (YYYY-MM-DD)
            to_date: End date in ISO format (YYYY-MM-DD), defaults to from_date
            count: Number of articles to fetch

        Returns:
            List of article dictionaries

        Raises:
            APIClientError: If the API request fails
        """
        try:
            # If no to_date specified, use from_date (single day)
            if to_date is None:
                to_date = from_date

            params = {
                "apiKey": NEWS_API_KEY,
                "q": "news OR world OR technology OR business",  # Broad query to get diverse news
                "from": from_date,
                "to": to_date,
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": count
            }

            response = requests.get(NEWS_API_EVERYTHING_URL, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()

            if data.get('status') != 'ok':
                raise APIClientError(f"NewsAPI error: {data.get('message', 'Unknown error')}")

            return data.get('articles', [])

        except requests.RequestException as e:
            raise APIClientError(f"Failed to fetch news: {str(e)}") from e


class WeatherAPIClient:
    """Client for fetching weather from OpenWeatherMap"""

    @staticmethod
    def fetch_weather(location: str) -> Optional[Dict[str, Any]]:
        """
        Fetch weather data for a location

        Args:
            location: City name

        Returns:
            Weather data dictionary, or None if location not found

        Raises:
            APIClientError: If the API request fails
        """
        try:
            params = {
                "q": location,
                "appid": WEATHER_API_KEY,
                "units": "metric"  # Use Celsius
            }

            response = requests.get(WEATHER_API_URL, params=params, timeout=REQUEST_TIMEOUT)

            # Handle 404 (location not found) gracefully
            if response.status_code == 404:
                return None

            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            raise APIClientError(f"Failed to fetch weather for {location}: {str(e)}") from e


class StockAPIClient:
    """Client for fetching stock data from Tiingo"""

    @staticmethod
    def fetch_stock_price(ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch stock price for a ticker symbol

        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'SPY')

        Returns:
            Stock data dictionary, or None if ticker not found

        Raises:
            APIClientError: If the API request fails
        """
        try:
            url = f"{TIINGO_API_URL}/{ticker}/prices"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Token {TIINGO_API_KEY}"
            }

            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)

            # Handle 404 (ticker not found) gracefully
            if response.status_code == 404:
                return None

            response.raise_for_status()
            data = response.json()

            # Return the most recent data point
            if data and len(data) > 0:
                return data[0]

            return None

        except requests.RequestException as e:
            raise APIClientError(f"Failed to fetch stock data for {ticker}: {str(e)}") from e
