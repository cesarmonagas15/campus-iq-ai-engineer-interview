#!/usr/bin/env python3
"""Demo script to run the News Aggregator"""
import os
from dotenv import load_dotenv
from src.api_clients import NewsAPIClient
from src.database import Database
from src.entity_extraction import extract_entities
from src.aggregator import NewsAggregator

# Load environment variables
load_dotenv()


def main():
    """Run the news aggregator demo"""
    print("=" * 60)
    print("News Aggregator - TDD Implementation Demo")
    print("=" * 60)
    print()

    # Initialize components
    print("Initializing components...")
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        print("ERROR: NEWS_API_KEY not found in .env file")
        return

    news_client = NewsAPIClient(api_key)
    database = Database(":memory:")

    # For now, weather and stock clients are None (not implemented yet)
    aggregator = NewsAggregator(
        news_client=news_client,
        weather_client=None,
        stock_client=None,
        database=database
    )
    print("✓ Components initialized")
    print()

    # Fetch news articles
    print("Fetching news articles from NewsAPI...")
    try:
        articles = news_client.fetch_articles(
            from_date="2025-11-16",
            to_date="2025-11-17",
            count=5
        )
        print(f"✓ Fetched {len(articles)} articles")
        print()
    except Exception as e:
        print(f"ERROR fetching articles: {e}")
        return

    # Process each article
    print("Processing articles...")
    print("-" * 60)

    for i, article in enumerate(articles, 1):
        title = article.get('title', 'No title')
        description = article.get('description', '')
        url = article.get('url', '')
        published_at = article.get('publishedAt', '')
        source = article.get('source', {}).get('name', 'Unknown')

        print(f"\n[{i}] {title}")
        print(f"    Source: {source}")
        print(f"    Published: {published_at}")

        # Extract entities from title + description
        text = f"{title} {description}"
        entities = extract_entities(text)

        locations = entities['locations']
        companies = entities['companies']

        if locations:
            print(f"    Locations: {', '.join(locations)}")
        if companies:
            print(f"    Companies: {', '.join(companies)}")

        # Store in database
        news_id = database.insert_news(
            headline=title,
            description=description,
            url=url,
            published_at=published_at,
            source=source
        )

        # Store entities (for demonstration - linking to news article)
        for location in locations:
            cursor = database.connection.cursor()
            cursor.execute(
                "INSERT OR IGNORE INTO news_entities (news_id, entity_type, entity_value) VALUES (?, ?, ?)",
                (news_id, 'location', location)
            )

        for company in companies:
            cursor = database.connection.cursor()
            cursor.execute(
                "INSERT OR IGNORE INTO news_entities (news_id, entity_type, entity_value) VALUES (?, ?, ?)",
                (news_id, 'company', company)
            )

        database.connection.commit()

    print()
    print("-" * 60)
    print()

    # Summary from database
    print("Database Summary:")
    articles_in_db = database.get_news()
    print(f"✓ {len(articles_in_db)} articles stored in database")

    # Count entities
    cursor = database.connection.cursor()
    cursor.execute("SELECT COUNT(DISTINCT entity_value) FROM news_entities WHERE entity_type='location'")
    location_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT entity_value) FROM news_entities WHERE entity_type='company'")
    company_count = cursor.fetchone()[0]

    print(f"✓ {location_count} unique locations extracted")
    print(f"✓ {company_count} unique companies extracted")
    print()

    # Show extracted entities
    if location_count > 0:
        cursor.execute("SELECT DISTINCT entity_value FROM news_entities WHERE entity_type='location'")
        locations = [row[0] for row in cursor.fetchall()]
        print(f"Locations found: {', '.join(locations)}")

    if company_count > 0:
        cursor.execute("SELECT DISTINCT entity_value FROM news_entities WHERE entity_type='company'")
        companies = [row[0] for row in cursor.fetchall()]
        print(f"Companies found: {', '.join(companies)}")

    print()
    print("=" * 60)
    print("Demo complete! All components working together.")
    print("=" * 60)

    database.close()


if __name__ == "__main__":
    main()
