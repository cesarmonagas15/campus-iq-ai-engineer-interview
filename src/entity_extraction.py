"""Entity extraction functions for news text"""
from typing import List, Dict
import re


# Known locations to match
LOCATIONS = {
    'new york', 'los angeles', 'chicago', 'houston', 'san francisco',
    'seattle', 'boston', 'miami', 'washington', 'london', 'paris',
    'tokyo', 'berlin', 'sydney', 'toronto'
}

# Company name to ticker mapping
COMPANY_TICKERS = {
    'apple': 'AAPL',
    'microsoft': 'MSFT',
    'amazon': 'AMZN',
    'google': 'GOOGL',
    'meta': 'META',
    'facebook': 'META',
    'tesla': 'TSLA',
    'netflix': 'NFLX',
    'nvidia': 'NVDA',
}


def extract_locations(text: str) -> List[str]:
    """Extract location names from text

    Args:
        text: Input text to search

    Returns:
        List of location names found (title case)
    """
    if not text:
        return []

    text_lower = text.lower()
    found = []

    for location in LOCATIONS:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(location) + r'\b'
        if re.search(pattern, text_lower):
            # Return title case
            found.append(location.title())

    return found


def extract_companies(text: str) -> List[str]:
    """Extract company ticker symbols from text

    Args:
        text: Input text to search

    Returns:
        List of unique ticker symbols found
    """
    if not text:
        return []

    text_lower = text.lower()
    found = set()

    for company, ticker in COMPANY_TICKERS.items():
        pattern = r'\b' + re.escape(company) + r'\b'
        if re.search(pattern, text_lower):
            found.add(ticker)

    return list(found)


def extract_entities(text: str) -> Dict[str, List[str]]:
    """Extract both locations and companies from text

    Args:
        text: Input text to search

    Returns:
        Dict with 'locations' and 'companies' keys
    """
    return {
        'locations': extract_locations(text),
        'companies': extract_companies(text)
    }
