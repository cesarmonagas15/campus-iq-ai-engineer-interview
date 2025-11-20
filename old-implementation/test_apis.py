"""
Phase 1: Test API connections and explore data structures
"""
import json
import os
from datetime import datetime

from dotenv import load_dotenv
import requests

# Load environment variables from .env file
load_dotenv()

# API Keys from environment variables
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
TIINGO_API_KEY = os.getenv("TIINGO_API_KEY")


def test_news_api():
    """Test NewsAPI - fetch top 10 headlines"""
    print("\n" + "="*60)
    print("TESTING NEWSAPI")
    print("="*60)

    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "apiKey": NEWS_API_KEY,
        "country": "us",  # You can change this
        "pageSize": 10
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        print(f"✓ Status: {response.status_code}")
        print(f"✓ Total Results: {data.get('totalResults', 0)}")
        print(f"✓ Articles Returned: {len(data.get('articles', []))}")

        # Show first article structure
        if data.get('articles'):
            print("\n📰 Sample Article Structure:")
            article = data['articles'][0]
            content = article.get('content', '')
            content_preview = content[:100] + "..." if content else None
            print(json.dumps({
                "title": article.get('title'),
                "description": article.get('description'),
                "url": article.get('url'),
                "publishedAt": article.get('publishedAt'),
                "source": article.get('source'),
                "content": content_preview
            }, indent=2))

        return data
    except Exception as e:
        print(f"✗ Error: {e}")
        return None


def test_weather_api(location="London"):
    """Test OpenWeatherMap - fetch weather for a location"""
    print("\n" + "="*60)
    print(f"TESTING OPENWEATHERMAP - Location: {location}")
    print("="*60)

    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": location,
        "appid": WEATHER_API_KEY,
        "units": "metric"  # Use celsius
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        print(f"✓ Status: {response.status_code}")
        print(f"✓ Location: {data.get('name')}, {data.get('sys', {}).get('country')}")

        print("\n🌤️  Sample Weather Structure:")
        print(json.dumps({
            "location": data.get('name'),
            "temperature": data.get('main', {}).get('temp'),
            "feels_like": data.get('main', {}).get('feels_like'),
            "description": data.get('weather', [{}])[0].get('description'),
            "humidity": data.get('main', {}).get('humidity'),
            "timestamp": data.get('dt')
        }, indent=2))

        return data
    except Exception as e:
        print(f"✗ Error: {e}")
        return None


def test_tiingo_api(ticker="SPY"):
    """Test Tiingo - fetch stock price for a ticker"""
    print("\n" + "="*60)
    print(f"TESTING TIINGO - Ticker: {ticker}")
    print("="*60)

    url = f"https://api.tiingo.com/tiingo/daily/{ticker}/prices"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {TIINGO_API_KEY}"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        print(f"✓ Status: {response.status_code}")

        if data and len(data) > 0:
            latest = data[0]
            print("\n📈 Sample Stock Structure:")
            print(json.dumps({
                "ticker": ticker,
                "date": latest.get('date'),
                "close": latest.get('close'),
                "open": latest.get('open'),
                "high": latest.get('high'),
                "low": latest.get('low'),
                "volume": latest.get('volume')
            }, indent=2))

        return data
    except Exception as e:
        print(f"✗ Error: {e}")
        return None


def main():
    """Main function to run API tests"""
    print("\n🚀 Starting API Connection Tests...")
    print(f"📅 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Test all APIs
    news_data = test_news_api()
    weather_data = test_weather_api("New York")
    stock_data = test_tiingo_api("SPY")  # S&P 500 ETF

    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"✓ NewsAPI: {'Working' if news_data else 'Failed'}")
    print(f"✓ OpenWeatherMap: {'Working' if weather_data else 'Failed'}")
    print(f"✓ Tiingo: {'Working' if stock_data else 'Failed'}")

    if news_data and weather_data and stock_data:
        print("\n✅ All APIs are working! Ready for Phase 2.")
    else:
        print("\n⚠️  Some APIs failed. Please check the errors above.")


if __name__ == "__main__":
    main()
