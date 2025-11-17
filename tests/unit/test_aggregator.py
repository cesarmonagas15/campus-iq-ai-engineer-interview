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
