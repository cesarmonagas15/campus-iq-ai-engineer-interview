"""Entity extraction functions for news text"""
from typing import List
import re


# Known locations to match
LOCATIONS = {
    'new york', 'los angeles', 'chicago', 'houston', 'san francisco',
    'seattle', 'boston', 'miami', 'washington', 'london', 'paris',
    'tokyo', 'berlin', 'sydney', 'toronto'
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
