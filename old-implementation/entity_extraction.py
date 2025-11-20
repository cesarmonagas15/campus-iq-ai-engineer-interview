"""
Entity extraction module for extracting locations and companies from news text
"""
import re
from typing import Optional, List


# Common US cities and locations
COMMON_LOCATIONS = {
    'new york', 'los angeles', 'chicago', 'houston', 'phoenix', 'philadelphia',
    'san antonio', 'san diego', 'dallas', 'san jose', 'austin', 'jacksonville',
    'san francisco', 'columbus', 'charlotte', 'indianapolis', 'seattle',
    'denver', 'washington', 'boston', 'detroit', 'nashville', 'memphis',
    'portland', 'las vegas', 'miami', 'atlanta', 'cleveland', 'baltimore',
    'london', 'paris', 'tokyo', 'berlin', 'moscow', 'beijing', 'sydney',
    'toronto', 'mumbai', 'dubai', 'singapore', 'hong kong', 'seoul',
    'madrid', 'rome', 'amsterdam', 'brussels', 'vienna', 'washington dc'
}

# Company name to ticker mapping (common companies that appear in news)
COMPANY_TICKER_MAP = {
    # Tech companies
    'apple': 'AAPL',
    'microsoft': 'MSFT',
    'amazon': 'AMZN',
    'google': 'GOOGL',
    'alphabet': 'GOOGL',
    'meta': 'META',
    'facebook': 'META',
    'tesla': 'TSLA',
    'nvidia': 'NVDA',
    'netflix': 'NFLX',
    'intel': 'INTC',
    'amd': 'AMD',
    'oracle': 'ORCL',
    'salesforce': 'CRM',
    'adobe': 'ADBE',
    'cisco': 'CSCO',
    'ibm': 'IBM',
    'twitter': 'TWTR',
    'uber': 'UBER',
    'lyft': 'LYFT',
    'airbnb': 'ABNB',
    'spotify': 'SPOT',
    'snap': 'SNAP',
    'pinterest': 'PINS',

    # Financial
    'jpmorgan': 'JPM',
    'jp morgan': 'JPM',
    'bank of america': 'BAC',
    'wells fargo': 'WFC',
    'goldman sachs': 'GS',
    'morgan stanley': 'MS',
    'citigroup': 'C',
    'visa': 'V',
    'mastercard': 'MA',
    'paypal': 'PYPL',
    'square': 'SQ',
    'american express': 'AXP',

    # Retail
    'walmart': 'WMT',
    'target': 'TGT',
    'costco': 'COST',
    'home depot': 'HD',
    'lowes': 'LOW',
    'nike': 'NKE',
    'starbucks': 'SBUX',
    'mcdonalds': 'MCD',
    'chipotle': 'CMG',

    # Auto
    'ford': 'F',
    'gm': 'GM',
    'general motors': 'GM',
    'toyota': 'TM',

    # Pharma/Healthcare
    'pfizer': 'PFE',
    'moderna': 'MRNA',
    'johnson & johnson': 'JNJ',
    'merck': 'MRK',
    'abbott': 'ABT',
    'cvs': 'CVS',
    'walgreens': 'WBA',
    'unitedhealth': 'UNH',

    # Energy
    'exxon': 'XOM',
    'exxonmobil': 'XOM',
    'chevron': 'CVX',
    'conocophillips': 'COP',
    'shell': 'SHEL',

    # Others
    'boeing': 'BA',
    'caterpillar': 'CAT',
    'ge': 'GE',
    'general electric': 'GE',
    '3m': 'MMM',
    'disney': 'DIS',
    'comcast': 'CMCSA',
    'verizon': 'VZ',
    'at&t': 'T',
    'att': 'T',
}


def extract_first_location(text: str) -> Optional[str]:
    """
    Extract the first location mentioned in the text

    Args:
        text: News headline or description

    Returns:
        First location found, or None if no location found
    """
    if not text:
        return None

    text_lower = text.lower()

    # Check for each known location
    for location in COMMON_LOCATIONS:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(location) + r'\b'
        if re.search(pattern, text_lower):
            # Return capitalized version
            return location.title()

    return None


def extract_companies(text: str) -> List[str]:
    """
    Extract company ticker symbols mentioned in the text

    Args:
        text: News headline or description

    Returns:
        List of ticker symbols found (may be empty)
    """
    if not text:
        return []

    text_lower = text.lower()
    tickers = []

    # Check for each known company
    for company_name, ticker in COMPANY_TICKER_MAP.items():
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(company_name) + r'\b'
        if re.search(pattern, text_lower):
            if ticker not in tickers:  # Avoid duplicates
                tickers.append(ticker)

    return tickers


def extract_entities_from_article(headline: str, description: str = None):
    """
    Extract all entities (location and companies) from a news article

    Args:
        headline: Article headline
        description: Article description

    Returns:
        Tuple of (first_location, list_of_tickers)
    """
    # Combine headline and description for better extraction
    combined_text = headline
    if description:
        combined_text += " " + description

    location = extract_first_location(combined_text)
    companies = extract_companies(combined_text)

    return location, companies


# Default ticker for when no companies are mentioned
DEFAULT_TICKER = 'SPY'  # S&P 500 ETF
