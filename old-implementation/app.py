"""
Main application logic for the news aggregator
Orchestrates data fetching, entity extraction, and database population
"""
from typing import Set
import logging

from database import Database
from api_client import NewsAPIClient, WeatherAPIClient, StockAPIClient, APIClientError
from entity_extraction import extract_entities_from_article, DEFAULT_TICKER

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class NewsAggregator:
    """Main application class for aggregating news, weather, and stock data"""

    def __init__(self, db: Database):
        """
        Initialize the news aggregator

        Args:
            db: Database instance
        """
        self.db = db
        self.news_client = NewsAPIClient()
        self.weather_client = WeatherAPIClient()
        self.stock_client = StockAPIClient()

    def fetch_and_populate_data(self, news_count: int = 10, from_date: str = None, to_date: str = None):
        """
        Main function to fetch data from all APIs and populate the database

        Args:
            news_count: Number of news articles to fetch
            from_date: Optional start date in YYYY-MM-DD format
            to_date: Optional end date in YYYY-MM-DD format

        Returns:
            Dictionary with counts of fetched items
        """
        logger.info("Starting data fetch and population...")

        # Track unique locations and tickers to avoid duplicate API calls
        locations_to_fetch: Set[str] = set()
        tickers_to_fetch: Set[str] = set()

        # Step 1: Fetch news articles
        try:
            if from_date:
                logger.info(f"Fetching {news_count} news articles from {from_date} to {to_date or from_date}...")
                articles = self.news_client.fetch_news_by_date(
                    from_date=from_date,
                    to_date=to_date,
                    count=news_count
                )
            else:
                logger.info(f"Fetching top {news_count} news articles...")
                articles = self.news_client.fetch_top_headlines(count=news_count)
            logger.info(f"Fetched {len(articles)} articles")
        except APIClientError as e:
            logger.error(f"Failed to fetch news: {e}")
            return {
                "news_count": 0,
                "weather_count": 0,
                "stock_count": 0,
                "locations": [],
                "tickers": [],
                "error": str(e)
            }

        # Step 2: Process each article and extract entities
        news_ids = []
        for article in articles:
            headline = article.get('title', '')
            description = article.get('description', '')
            url = article.get('url', '')
            published_at = article.get('publishedAt', '')

            if not headline or not published_at:
                continue

            # Extract location and companies
            location, companies = extract_entities_from_article(headline, description)

            # Insert news article
            news_id = self.db.insert_news(
                headline=headline,
                description=description,
                url=url,
                published_at=published_at,
                first_location=location
            )
            news_ids.append(news_id)

            # Track location for weather fetch
            if location:
                locations_to_fetch.add(location)

            # Track companies for stock fetch
            if companies:
                for ticker in companies:
                    tickers_to_fetch.add(ticker)
                    # Link this news article to the company
                    self.db.link_news_to_company(news_id, ticker)
            else:
                # No companies mentioned, use default S&P 500
                tickers_to_fetch.add(DEFAULT_TICKER)
                self.db.link_news_to_company(news_id, DEFAULT_TICKER)

        logger.info(f"Inserted {len(news_ids)} news articles into database")

        # Step 3: Fetch weather for all unique locations
        weather_count = 0
        for location in locations_to_fetch:
            try:
                logger.info(f"Fetching weather for {location}...")
                weather_data = self.weather_client.fetch_weather(location)

                if weather_data:
                    self.db.insert_weather(
                        location=weather_data.get('name', location),
                        temperature=weather_data.get('main', {}).get('temp', 0),
                        feels_like=weather_data.get('main', {}).get('feels_like', 0),
                        description=weather_data.get('weather', [{}])[0].get('description', ''),
                        humidity=weather_data.get('main', {}).get('humidity', 0)
                    )
                    weather_count += 1
                else:
                    logger.warning(f"No weather data found for {location}")

            except APIClientError as e:
                logger.error(f"Failed to fetch weather for {location}: {e}")

        logger.info(f"Fetched weather for {weather_count} locations")

        # Step 4: Fetch stock prices for all unique tickers
        stock_count = 0
        for ticker in tickers_to_fetch:
            try:
                logger.info(f"Fetching stock data for {ticker}...")
                stock_data = self.stock_client.fetch_stock_price(ticker)

                if stock_data:
                    self.db.insert_stock(
                        company=ticker,  # We could enhance this with full company names
                        ticker=ticker,
                        price=stock_data.get('close', 0),
                        open_price=stock_data.get('open'),
                        high=stock_data.get('high'),
                        low=stock_data.get('low'),
                        volume=stock_data.get('volume')
                    )
                    stock_count += 1
                else:
                    logger.warning(f"No stock data found for {ticker}")

            except APIClientError as e:
                logger.error(f"Failed to fetch stock data for {ticker}: {e}")

        logger.info(f"Fetched stock data for {stock_count} tickers")

        # Return summary
        return {
            "news_count": len(news_ids),
            "weather_count": weather_count,
            "stock_count": stock_count,
            "locations": list(locations_to_fetch),
            "tickers": list(tickers_to_fetch)
        }

    def get_top_news_with_data(self, limit: int = 5):
        """
        Get top news articles with related weather and stock data

        Args:
            limit: Number of articles to retrieve

        Returns:
            List of news articles with nested weather and stock data
        """
        return self.db.get_news_with_related_data(limit)


def main():
    """Main entry point for testing"""
    # Create database (in-memory)
    db = Database(":memory:")

    # Create aggregator
    aggregator = NewsAggregator(db)

    # Fetch and populate data
    print("\n" + "="*60)
    print("FETCHING DATA FROM APIS")
    print("="*60)
    summary = aggregator.fetch_and_populate_data(news_count=10)

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"News articles: {summary.get('news_count', 0)}")
    print(f"Weather locations: {summary.get('weather_count', 0)}")
    print(f"Stock tickers: {summary.get('stock_count', 0)}")
    print(f"Locations tracked: {', '.join(summary.get('locations', []))}")
    print(f"Tickers tracked: {', '.join(summary.get('tickers', []))}")

    # Get top 5 news with related data
    print("\n" + "="*60)
    print("TOP 5 NEWS WITH RELATED DATA")
    print("="*60)
    news_data = aggregator.get_top_news_with_data(limit=5)

    for i, article in enumerate(news_data, 1):
        print(f"\n{i}. {article['headline']}")
        print(f"   Published: {article['published_at']}")
        print(f"   URL: {article['url']}")

        # Weather
        if article.get('weather'):
            weather = article['weather']
            print(f"   Weather ({weather['location']}): {weather['temperature']}°C, "
                  f"{weather['description']}")
        else:
            print("   Weather: No location data")

        # Stocks
        if article.get('stocks'):
            print("   Stocks:")
            for stock in article['stocks']:
                print(f"     - {stock['ticker']}: ${stock['price']:.2f}")
        else:
            print("   Stocks: None mentioned")

    # Close database
    db.close()


if __name__ == "__main__":
    main()
