# Ticombo Event Scraper

A Python scraper for extracting event listings from [Ticombo.com](https://www.ticombo.com/) using the [ScrapingAnt](https://scrapingant.com/) web scraping API.

## Features

- Scrapes event listings from Ticombo's discovery API
- Extracts comprehensive event details:
  - Event name and description
  - Artist/performer information
  - Event date/time with timezone
  - Venue name
  - City and country
  - Category and subcategory
  - Available ticket count
  - Price information (start, average, max)
  - Direct event URL
- Supports pagination for bulk scraping
- Filter by category (sports, music, theatre, other)
- Search by keyword
- Exports data to CSV and JSON formats
- Deduplicates events automatically

## Prerequisites

- Python 3.8+
- ScrapingAnt API key ([Get free API key](https://scrapingant.com/))

> **Note:** The ScrapingAnt free plan has a concurrency limit of 1 thread. For higher throughput, consider upgrading to a paid plan.

## Installation

1. Clone this repository:
```bash
git clone https://github.com/kami4ka/ticombo-scraper.git
cd ticombo-scraper
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set your ScrapingAnt API key:
```bash
export SCRAPINGANT_API_KEY="your_api_key_here"
```

## Usage

### Basic Usage

Scrape events from Ticombo:
```bash
python main.py
```

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --pages INT          Number of pages to scrape (default: 1, each page = 20 events)
  --per-page INT       Results per page (default: 20, max: 100)
  --category TEXT      Filter by category: sports, music, theatre, other
  --keyword TEXT       Search keyword
  --multi-category     Scrape all categories
  -o, --output PATH    Output CSV file path (default: output/ticombo_events.csv)
  --json               Also export to JSON format
  -v, --verbose        Enable verbose output
  --api-key TEXT       ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)
```

### Examples

Scrape with verbose output:
```bash
python main.py --verbose
```

Scrape music events only:
```bash
python main.py --category music
```

Scrape multiple pages:
```bash
python main.py --pages 3 --per-page 20 --verbose
```

Search for specific events:
```bash
python main.py --keyword "Taylor Swift" --verbose
```

Scrape all categories:
```bash
python main.py --multi-category --pages 2 --verbose
```

Export to both CSV and JSON:
```bash
python main.py --json -o output/events.csv
```

## Output Format

### CSV Fields

| Field | Description | Example |
|-------|-------------|---------|
| event_id | Unique event identifier | e05a9a01-70ff-48c1-ac1d-02ebc29aa51d |
| name | Event name | Bill Bailey |
| description | Event description | Bill Bailey Hull |
| artist | Artist/performer name | Bill Bailey |
| datetime | Event date/time (ISO format) | 2026-12-04T19:00:00.000Z |
| timezone | Event timezone | Europe/London |
| venue | Venue name | Connexin Live |
| city | City | Hull |
| country | Country code | GB |
| category | Event category | theatre |
| subcategory | Event subcategory | theatre & comedy |
| available_tickets | Number of tickets available | 44 |
| start_price | Starting price | 133.9 |
| avg_price | Average price | 337.32 |
| max_price | Maximum price | 515.0 |
| currency | Currency code | EUR |
| event_url | Direct link to event | https://www.ticombo.com/en/... |

### Sample Output

```csv
event_id,name,description,artist,datetime,timezone,venue,city,country,category,subcategory,available_tickets,start_price,avg_price,max_price,currency,event_url
e05a9a01-70ff-48c1-ac1d-02ebc29aa51d,Bill Bailey,Bill Bailey Hull,Bill Bailey,2026-12-04T19:00:00.000Z,Europe/London,Connexin Live,Hull,GB,theatre,theatre & comedy,44,133.9,337.32,515.0,EUR,https://www.ticombo.com/en/theatre-tickets/theatre-and-comedy-tickets/bill-bailey-2612041900/e05a9a01-70ff-48c1-ac1d-02ebc29aa51d
```

## Project Structure

```
TicomboScraper/
├── config.py          # Configuration settings
├── models.py          # Event and EventCollection data classes
├── utils.py           # Utility functions
├── scraper.py         # Main scraper class
├── main.py            # CLI entry point
├── requirements.txt   # Python dependencies
├── .gitignore         # Git ignore patterns
├── output/            # Output directory for scraped data
│   └── .gitkeep
└── README.md          # This file
```

## API Details

This scraper uses Ticombo's discovery API which supports:
- Pagination via `page` and `limit` parameters
- Category filtering
- Keyword search
- Sorting by various fields

The API returns comprehensive event data including pricing, availability, and venue information.

## License

MIT License

## Disclaimer

This scraper is for educational purposes only. Please respect Ticombo's terms of service and rate limits when using this tool. Always ensure your scraping activities comply with applicable laws and website policies.
