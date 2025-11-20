# News Aggregator Application

A web application that integrates data from multiple APIs to display top news stories with relevant weather and stock market information. Built for the Ultrathink AI Coding Interview.

## Features

- **News Integration**: Fetches top 10 news headlines from NewsAPI
- **Weather Data**: Displays weather for locations mentioned in news articles
- **Stock Prices**: Shows stock prices for companies mentioned in news or S&P 500 as default
- **In-Memory Database**: Uses SQLite for fast data management during runtime
- **Interactive UI**: Streamlit-based web interface with date filtering
- **Date Filtering**: Filter news by date within the past week

## Technology Stack

- **Python 3.13**
- **SQLite** (in-memory database)
- **APIs**:
  - NewsAPI (news headlines)
  - OpenWeatherMap (weather data)
  - Tiingo (stock prices)
- **UI Framework**: Streamlit
- **Libraries**: requests, python-dotenv, pandas

## Project Structure

```
interview/
├── .env                     # API keys (not in git)
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
├── README.md                # This file
├── database.py              # Database layer (SQLite)
├── entity_extraction.py     # Entity extraction logic
├── api_client.py            # API client wrappers
├── app.py                   # Main application logic
├── streamlit_app.py         # Streamlit UI
├── test_apis.py             # API connection tests
└── venv/                    # Virtual environment
```

## Setup Instructions

### 1. Clone or navigate to the project directory

```bash
cd interview
```

### 2. Create and activate virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Create a `.env` file in the project root with your API keys:

```env
NEWS_API_KEY=your_newsapi_key_here
WEATHER_API_KEY=your_openweathermap_key_here
TIINGO_API_KEY=your_tiingo_key_here
```

**Note**: The API keys are already configured for this project.

## Running the Application

### Option 1: Web UI (Recommended)

Run the Streamlit web application:

```bash
streamlit run streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

**UI Features**:
- View top news headlines with related weather and stock data
- Filter news by date (past week)
- Adjust number of articles to display (1-10)
- Refresh data to fetch latest news

### Option 2: Command Line

Run the console version:

```bash
python app.py
```

This will fetch data and display results in the terminal.

### Option 3: Test APIs

Test API connections:

```bash
python test_apis.py
```

## How It Works

### Data Flow

1. **Fetch News**: Application fetches top 10 news articles from NewsAPI
2. **Extract Entities**:
   - Extracts location names from headlines/descriptions
   - Extracts company names and maps to stock tickers
3. **Fetch Weather**: Retrieves weather data for extracted locations
4. **Fetch Stocks**: Retrieves stock prices for extracted companies (or S&P 500 as default)
5. **Store in Database**: All data stored in SQLite in-memory database
6. **Display**: UI shows news with related weather and stock data

### Data Relationships

```
News (central entity)
  ├── Location → Weather
  └── Companies → Stocks
```

### Entity Extraction

The application uses **pattern matching** to extract entities:
- **Locations**: Matches against ~50 common cities worldwide
- **Companies**: Matches against ~60 major companies and maps to ticker symbols
- Falls back to S&P 500 (SPY) when no companies are mentioned

## Database Schema

```sql
-- News articles
news (id, headline, description, url, published_at, first_location)

-- Weather data
weather (id, location, temperature, feels_like, description, humidity)

-- Stock data
stocks (id, company, ticker, price, open_price, high, low, volume)

-- Junction table
news_companies (news_id, ticker)
```

## API Documentation

### NewsAPI
- Endpoint: `https://newsapi.org/v2/top-headlines`
- Returns: Top news headlines by country

### OpenWeatherMap
- Endpoint: `http://api.openweathermap.org/data/2.5/weather`
- Returns: Current weather for a location

### Tiingo
- Endpoint: `https://api.tiingo.com/tiingo/daily/{ticker}/prices`
- Returns: Latest stock price data for a ticker

## Development Notes

### Phase 1: API Testing
- Verified all API connections
- Explored response structures
- Implemented secure API key storage

### Phase 2: Data Layer
- Built database schema with proper relationships
- Implemented entity extraction (pattern matching approach)
- Created API client wrappers with error handling
- Orchestrated data fetching and storage

### Phase 3: User Interface
- Built Streamlit web UI
- Added date filtering (past week)
- Implemented responsive card-based layout
- Added data refresh functionality

## Future Enhancements

- Use NLP (spaCy) for better entity extraction
- Add caching to reduce API calls
- Implement persistent database option
- Add more stock market indicators
- Support multiple countries/languages
- Add sentiment analysis for news
- Create data visualization charts

## Troubleshooting

### APIs not working
- Check `.env` file has correct API keys
- Verify API keys are active and have credits
- Check internet connection

### Database errors
- Ensure SQLite3 is installed (bundled with Python)
- Check file permissions

### Streamlit not starting
- Run: `streamlit run streamlit_app.py --server.headless true`
- Check port 8501 is not in use

## License

This project was created for the Ultrathink AI Coding Interview (2025-11-10).

## Author

Built with Claude Code
