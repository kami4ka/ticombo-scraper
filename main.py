"""CLI entry point for Ticombo scraper."""
import argparse
import os
import sys

from config import Config
from scraper import TicomboScraper


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Scrape event listings from Ticombo.com"
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=1,
        help="Number of pages to scrape (default: 1, each page = 20 events)",
    )
    parser.add_argument(
        "--per-page",
        type=int,
        default=20,
        help="Results per page (default: 20, max: 100)",
    )
    parser.add_argument(
        "--category",
        type=str,
        choices=["sports", "music", "theatre", "other"],
        default="",
        help="Filter by category",
    )
    parser.add_argument(
        "--keyword",
        type=str,
        default="",
        help="Search keyword",
    )
    parser.add_argument(
        "--multi-category",
        action="store_true",
        help="Scrape all categories",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="output/ticombo_events.csv",
        help="Output CSV file path",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Also export to JSON format",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )

    args = parser.parse_args()

    # Ensure output directory exists
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

    try:
        scraper = TicomboScraper(api_key=args.api_key, verbose=args.verbose)

        if args.multi_category:
            # Scrape all categories
            collection = scraper.scrape_by_category(
                pages_per_category=args.pages,
                per_page=args.per_page
            )
        elif args.pages > 1:
            # Multiple pages from single category or all
            collection = scraper.scrape_multiple_pages(
                pages=args.pages,
                per_page=args.per_page,
                category=args.category,
                keyword=args.keyword
            )
        else:
            # Single page
            collection = scraper.scrape_api(
                page=1,
                limit=args.per_page,
                category=args.category,
                keyword=args.keyword
            )

        if len(collection) == 0:
            print("No events found")
            return 1

        # Export to CSV
        collection.to_csv(args.output)
        print(f"Saved {len(collection)} events to {args.output}")

        # Optionally export to JSON
        if args.json:
            json_path = args.output.rsplit(".", 1)[0] + ".json"
            collection.to_json(json_path)
            print(f"Also saved to {json_path}")

        return 0

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
