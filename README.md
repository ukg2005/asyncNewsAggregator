# Async News Aggregator

A Python project that concurrently scrapes headlines and links from multiple news websites using `asyncio` and `aiohttp`, then saves the results to a JSON file.

---

## Project Structure

```
asyncNewsAggregator/
├── base_scraper.py         # Abstract base class for all scrapers
├── bbc_scraper.py          # BBC News scraper
├── techcrunch_scraper.py   # TechCrunch scraper
├── verge_scraper.py        # The Verge scraper
├── manager.py              # Orchestrates all scrapers concurrently
├── decorators.py           # Retry decorator with exponential backoff
├── data_handler.py         # Saves results to JSON
├── main.py                 # Entry point
├── example.py              # Standalone reference script (books.toscrape.com)
├── test_bbc_scraper.py     # Unit test for the BBC scraper
├── news.json               # Output file (generated at runtime)
├── scraper.log             # Log file (generated at runtime)
└── requirements.txt        # Python dependencies
```

---

## How It Works

### 1. Entry Point — `main.py`

Instantiates one scraper per news source, passes them to `NewsAggregator`, runs them all, and saves the results.

```
BBCScraper, TechCrunchScraper, VergeScraper
        ↓
  NewsAggregator.run_all()    ← runs all scrapers concurrently
        ↓
  DataHandler.save()          ← writes output to news.json
```

---

### 2. Base Class — `base_scraper.py`

**`BaseScraper`** is the abstract parent class that all site-specific scrapers inherit from.

| Attribute / Method | Purpose |
|--------------------|---------|
| `base_url` | The URL to scrape |
| `headers` | Browser-like User-Agent to avoid bot detection |
| `_results` | List that accumulates scraped articles |
| `_semaphore` | `asyncio.Semaphore` — limits concurrent requests (default: 5) |
| `timeout` | Per-request timeout in seconds (default: 10) |
| `fetch(url, session)` | Async HTTP GET with semaphore limiting; decorated with `@retry` |
| `parse(html)` | Abstract — must be overridden by subclasses |
| `run(session)` | Calls `fetch` then `parse`; returns list of articles |

The `fetch` method uses the shared `aiohttp.ClientSession` passed in from `NewsAggregator`, ensuring connection pooling across all scrapers.

---

### 3. Retry Decorator — `decorators.py`

**`@retry(max_attempts, base_delay)`** wraps an async function and retries it on `aiohttp.ClientError` or `asyncio.TimeoutError`.

- Retries up to `max_attempts` times (default: 3)
- Waits `base_delay * 2^attempt + random jitter` between attempts (exponential backoff)
- Logs a warning on each failed attempt and an error on the final failure
- Returns `None` if all attempts are exhausted

Applied to `BaseScraper.fetch` with `max_attempts=4`.

---

### 4. Scrapers — `bbc_scraper.py`, `techcrunch_scraper.py`, `verge_scraper.py`

Each scraper extends `BaseScraper` and implements `parse(html)` using **BeautifulSoup** to extract articles from the site's HTML structure.

All three return a list of dicts in this shape:
```python
{
    'Title': 'Article headline',
    'Link':  'https://full-url-to-article',
    'Source': 'BBC News' | 'TechCrunch' | 'The Verge'
}
```

#### `BBCScraper`
- URL: `https://www.bbc.com/news/`
- Finds: `<div data-testid="dundee-card">`
- Extracts headline from `<h2 data-testid="card-headline">` and link from `<a data-testid="internal-link">`
- Resolves relative URLs to absolute using `urljoin`

#### `TechCrunchScraper`
- URL: `https://www.techcrunch.com/`
- Finds: `<div class="wp-block-techcrunch-card">`
- Extracts headline and link from `<h3 class="loop-card__title"> a`

#### `VergeScraper`
- URL: `https://www.theverge.com/`
- Finds: `<div class="duet--content-cards--content-card">`
- Extracts the first `<a>` tag's text and href, resolves relative URLs

All scrapers skip articles where the title is 5 characters or fewer (filters out navigation noise).

---

### 5. Aggregator — `manager.py`

**`NewsAggregator`** takes a list of scraper instances and runs them all concurrently.

```python
async with aiohttp.ClientSession() as session:
    tasks = [scraper.run(session) for scraper in self.scrapers]
    all_results = await asyncio.gather(*tasks, return_exceptions=True)
```

- Uses a single shared `aiohttp.ClientSession` for efficiency
- `asyncio.gather(*tasks, return_exceptions=True)` runs all scrapers in parallel; failed scrapers return an exception instead of crashing the whole run
- Logs errors for any scraper that fails and continues collecting results from the rest

---

### 6. Data Handler — `data_handler.py`

**`DataHandler.save(articles, filename)`** writes the aggregated results to a JSON file.

Output format:
```json
{
    "scraped_at": "2026-01-21T21:42:06.676299",
    "total_articles": 184,
    "articles": [
        { "Title": "...", "Link": "...", "Source": "..." }
    ]
}
```

- `scraped_at`: ISO 8601 timestamp of when the scrape ran
- `total_articles`: total count of all articles collected
- `articles`: flat list of article dicts from all sources

---

### 7. Tests — `test_bbc_scraper.py`

Unit test for `BBCScraper.parse` using `pytest` and `pytest-asyncio`.

- Passes a minimal fake HTML string directly to `parse()` — no real HTTP request made
- Asserts the correct title is extracted
- Asserts the link is a full absolute BBC URL
- Run with: `pytest test_bbc_scraper.py`

---

### 8. Reference Script — `example.py`

A self-contained async scraper for `books.toscrape.com`. It is **not part of the main aggregator pipeline** — it serves as a reference implementation showing the patterns (fetch, retry, parse, save) that were refactored into the class-based structure used by the rest of the project.

---

## Dependencies (`requirements.txt`)

| Package | Purpose |
|---------|---------|
| `aiohttp` | Async HTTP client for making non-blocking web requests |
| `beautifulsoup4` / `bs4` | HTML parsing |
| `pytest` | Test runner |
| `pytest-asyncio` | Async test support for pytest |
| `requests` | Synchronous HTTP (used in example.py context) |
| `colorama` | Cross-platform terminal color output |
| `certifi` | SSL certificate bundle for HTTPS |

---

## Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# Run the scraper
python main.py

# Run tests
pytest test_bbc_scraper.py
```

Output is saved to `news.json` and logs are written to `scraper.log`.
