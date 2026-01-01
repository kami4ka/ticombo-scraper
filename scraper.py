"""Ticombo event scraper using ScrapingAnt API."""
import re
import json
import time
from typing import List, Optional

import requests

from config import Config
from models import Event, EventCollection
from utils import clean_text, build_event_url, safe_get


class TicomboScraper:
    """Scraper for Ticombo event listings."""

    def __init__(self, api_key: Optional[str] = None, verbose: bool = False):
        """
        Initialize the scraper.

        Args:
            api_key: ScrapingAnt API key (uses env var if not provided)
            verbose: Enable verbose output
        """
        self.api_key = api_key or Config.SCRAPINGANT_API_KEY
        self.verbose = verbose

        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key is required. "
                "Set SCRAPINGANT_API_KEY environment variable or pass api_key parameter."
            )

    def _log(self, message: str) -> None:
        """Print message if verbose mode is enabled."""
        if self.verbose:
            print(message)

    def _fetch_api(self, page: int = 1, limit: int = 20, category: str = "", keyword: str = "") -> Optional[dict]:
        """
        Fetch data from Ticombo API using ScrapingAnt.

        Args:
            page: Page number (1-based)
            limit: Number of results per page
            category: Category filter (optional)
            keyword: Search keyword (optional)

        Returns:
            JSON data or None if failed
        """
        # Build Ticombo API URL
        ticombo_url = (
            f"{Config.TICOMBO_API_URL}?"
            f"keyword={keyword}&lean=list&status=A&page={page}&limit={limit}"
        )
        if category:
            ticombo_url += f"&category={category}"

        params = {
            "url": ticombo_url,
            "x-api-key": self.api_key,
            "browser": str(Config.BROWSER_RENDERING).lower(),
        }

        self._log(f"Fetching API: page={page}, limit={limit}, category={category or 'all'}")

        try:
            response = requests.get(
                Config.SCRAPINGANT_API_URL,
                params=params,
                timeout=120,
            )
            response.raise_for_status()

            # Extract JSON from HTML wrapper (ScrapingAnt wraps API responses)
            text = response.text
            match = re.search(r'<pre[^>]*>(.+?)</pre>', text, re.DOTALL)
            if match:
                return json.loads(match.group(1))

            # Try parsing directly if not wrapped
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                # Try to find JSON in the response
                json_match = re.search(r'\{[\s\S]*"payload"[\s\S]*\}', text)
                if json_match:
                    return json.loads(json_match.group(0))

            self._log(f"Could not parse JSON from response")
            return None

        except requests.RequestException as e:
            self._log(f"Error fetching API: {e}")
            return None
        except json.JSONDecodeError as e:
            self._log(f"Error parsing JSON: {e}")
            return None

    def _parse_api_item(self, item: dict) -> Optional[Event]:
        """
        Parse a single event from API response.

        Args:
            item: API response item

        Returns:
            Event object or None if parsing failed
        """
        try:
            # Event basic info
            event_id = item.get("eventId", "")
            name = item.get("name", "")
            description = item.get("description", "")

            if not name:
                return None

            # Artist info
            artist = ""
            artists = safe_get(item, "rels", "artist")
            if artists and isinstance(artists, list) and len(artists) > 0:
                artist = artists[0].get("name", "")

            # Date info
            date_info = item.get("date", {}) or {}
            datetime_str = date_info.get("start", "")
            timezone = date_info.get("timezone", "")

            # Location info
            location = item.get("location", {}) or {}
            venue = location.get("venue", "") or safe_get(item, "venue", "name") or ""
            city = location.get("city", "")
            country = location.get("country", "")

            # Category info
            category = item.get("category", "")
            subcategory = item.get("subcategory", "")

            # Listing/inventory info
            listing = item.get("listing", {}) or {}
            inventory = item.get("inventory", {}) or {}

            available_tickets = listing.get("availableTickets", 0) or inventory.get("forSale", 0)
            start_price = listing.get("startPrice", 0.0) or inventory.get("startPrice", 0.0)
            avg_price = listing.get("avgPrice", 0.0)
            max_price = listing.get("maxPrice", 0.0)

            # Build event URL
            safe_url_name = item.get("safeUrlName", "")
            event_url = build_event_url(
                Config.TICOMBO_BASE_URL,
                category,
                subcategory,
                safe_url_name,
                event_id
            )

            return Event(
                event_id=event_id,
                name=name,
                description=description,
                artist=artist,
                datetime=datetime_str,
                timezone=timezone,
                venue=venue,
                city=city,
                country=country,
                category=category,
                subcategory=subcategory,
                available_tickets=available_tickets,
                start_price=start_price,
                avg_price=avg_price,
                max_price=max_price,
                currency="EUR",
                event_url=event_url,
            )

        except Exception as e:
            self._log(f"Error parsing API item: {e}")
            return None

    def scrape_api(
        self,
        page: int = 1,
        limit: int = 20,
        category: str = "",
        keyword: str = ""
    ) -> EventCollection:
        """
        Scrape events using the API.

        Args:
            page: Page number
            limit: Results per page
            category: Category filter
            keyword: Search keyword

        Returns:
            EventCollection with scraped events
        """
        data = self._fetch_api(page=page, limit=limit, category=category, keyword=keyword)

        if not data:
            return EventCollection()

        collection = EventCollection()

        # Check for error
        if data.get("error"):
            self._log(f"API returned error")
            return collection

        payload = data.get("payload", {})
        results = payload.get("results", [])
        total = payload.get("total", 0)

        self._log(f"Found {len(results)} events (total available: {total})")

        for item in results:
            event = self._parse_api_item(item)
            if event:
                collection.add_event(event)

        return collection

    def scrape_multiple_pages(
        self,
        pages: int = 2,
        per_page: int = 20,
        category: str = "",
        keyword: str = ""
    ) -> EventCollection:
        """
        Scrape multiple pages of events using API pagination.

        Args:
            pages: Number of pages to scrape
            per_page: Results per page
            category: Category filter
            keyword: Search keyword

        Returns:
            EventCollection with all scraped events
        """
        collection = EventCollection()

        for page in range(1, pages + 1):
            self._log(f"Scraping page {page}/{pages}")

            data = self._fetch_api(page=page, limit=per_page, category=category, keyword=keyword)

            if data and not data.get("error"):
                payload = data.get("payload", {})
                results = payload.get("results", [])
                self._log(f"Page {page}: Found {len(results)} events")

                for item in results:
                    event = self._parse_api_item(item)
                    if event:
                        collection.add_event(event)

                # Check if we've reached the end
                total = payload.get("total", 0)
                if page * per_page >= total:
                    self._log(f"Reached end of results at page {page}")
                    break
            else:
                self._log(f"Page {page}: No data returned")

            if page < pages:
                time.sleep(Config.REQUEST_DELAY)

        self._log(f"Total events collected: {len(collection)}")
        return collection

    def scrape_by_category(
        self,
        categories: List[str] = None,
        pages_per_category: int = 1,
        per_page: int = 20
    ) -> EventCollection:
        """
        Scrape events from multiple categories.

        Args:
            categories: List of categories to scrape (uses all if None)
            pages_per_category: Pages to scrape per category
            per_page: Results per page

        Returns:
            EventCollection with all scraped events
        """
        if categories is None:
            categories = Config.CATEGORIES

        collection = EventCollection()

        for cat in categories:
            self._log(f"\nScraping category: {cat}")
            cat_collection = self.scrape_multiple_pages(
                pages=pages_per_category,
                per_page=per_page,
                category=cat
            )
            for event in cat_collection:
                collection.add_event(event)

            if cat != categories[-1]:
                time.sleep(Config.REQUEST_DELAY)

        self._log(f"\nTotal unique events across all categories: {len(collection)}")
        return collection
