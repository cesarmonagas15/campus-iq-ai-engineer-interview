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
