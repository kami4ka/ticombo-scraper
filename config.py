"""Configuration settings for Ticombo scraper."""
import os


class Config:
    """Scraper configuration."""

    # ScrapingAnt API settings
    SCRAPINGANT_API_KEY = os.environ.get("SCRAPINGANT_API_KEY")
    SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

    # Ticombo API settings
    TICOMBO_API_URL = "https://www.ticombo.com/prod/discovery/search/events"
    TICOMBO_BASE_URL = "https://www.ticombo.com"

    # Browser rendering (required for API access)
    BROWSER_RENDERING = True

    # Request settings
    REQUEST_DELAY = 2  # seconds between requests
    DEFAULT_LIMIT = 20  # items per page

    # CSS selectors for HTML fallback scraping
    SELECTORS = {
        "event_card": "a[href*='/tickets/']",
        "event_title": "paragraph",
        "venue_name": "paragraph:nth-of-type(2)",
        "date_month": "[ref*='e'] generic:first-child",
        "date_day": "[ref*='e'] generic:nth-child(2)",
        "date_weekday": "[ref*='e'] generic:nth-child(3)",
        "location": "generic",
        "ticket_count": "generic",
        "price": "generic",
    }

    # Categories available on Ticombo
    CATEGORIES = [
        "sports",
        "music",
        "theatre",
        "other",
    ]
