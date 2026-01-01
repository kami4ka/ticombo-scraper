"""Utility functions for Ticombo scraper."""
import re
from typing import Optional
from datetime import datetime


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text content.

    Args:
        text: Raw text to clean

    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def format_datetime(iso_string: Optional[str]) -> str:
    """
    Format ISO datetime string to readable format.

    Args:
        iso_string: ISO format datetime string

    Returns:
        Formatted datetime string or original if parsing fails
    """
    if not iso_string:
        return ""
    try:
        dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M")
    except (ValueError, AttributeError):
        return iso_string


def build_event_url(base_url: str, category: str, subcategory: str, safe_url_name: str, event_id: str) -> str:
    """
    Build the full event URL.

    Args:
        base_url: Ticombo base URL
        category: Event category
        subcategory: Event subcategory
        safe_url_name: URL-safe event name
        event_id: Event ID

    Returns:
        Full event URL
    """
    # Map category to URL path
    category_paths = {
        "sports": "sports-tickets",
        "music": "music-tickets",
        "theatre": "theatre-tickets",
        "other": "other-tickets",
    }

    cat_path = category_paths.get(category, f"{category}-tickets")
    subcat_slug = subcategory.lower().replace(" ", "-").replace("&", "and") if subcategory else category

    return f"{base_url}/en/{cat_path}/{subcat_slug}-tickets/{safe_url_name}/{event_id}"


def format_price(price: Optional[float], currency: str = "EUR") -> str:
    """
    Format price with currency symbol.

    Args:
        price: Price value
        currency: Currency code

    Returns:
        Formatted price string
    """
    if price is None or price == 0:
        return ""

    symbols = {
        "EUR": "€",
        "GBP": "£",
        "USD": "$",
    }
    symbol = symbols.get(currency, currency)
    return f"{symbol}{price:.2f}"


def safe_get(data: dict, *keys, default=None):
    """
    Safely get nested dictionary value.

    Args:
        data: Dictionary to search
        keys: Keys to traverse
        default: Default value if not found

    Returns:
        Value at nested key or default
    """
    result = data
    for key in keys:
        if isinstance(result, dict):
            result = result.get(key)
        else:
            return default
        if result is None:
            return default
    return result
