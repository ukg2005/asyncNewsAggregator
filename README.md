# Async News Aggregator

A Python project that concurrently scrapes headlines and links from multiple news websites using `asyncio` and `aiohttp`, and serves them through a modern **FastAPI** web dashboard backed by a **SQLite** database.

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
├── data_handler.py         # Saves results to the SQLite database
├── models.py               # SQLModel schemas for data validation
├── database.py             # SQLite configuration and engine
├── main.py                 # FastAPI application and routes
├── templates/
│   └── index.html          # Jinja2 template for the dashboard UI
├── example.py              # Standalone reference script
├── test_bbc_scraper.py     # Unit test for the BBC scraper
├── database.db             # SQLite database (generated at runtime)
├── scraper.log             # Log file (generated at runtime)
└── requirements.txt        # Python dependencies
```

---

## How It Works

### 1. The Web Server — `main.py`

The project is driven by a **FastAPI** web server. It provides endpoints to view the aggregated news and trigger background scraping tasks.

- `GET /`: Renders the sleek UI dashboard using Jinja2 templates, complete with pagination and source filtering.
- `GET /articles`: A REST endpoint returning scraped articles from the database.
- `POST /scrape`: Triggers the async `NewsAggregator.run_all()` in the background without blocking the API.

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

### 6. Data Handler & Database — `data_handler.py`, `models.py`, `database.py`

We use **SQLModel** (which combines Pydantic and SQLAlchemy) to enforce strict schema validation and manage the SQLite database.

**`DataHandler.save(articles)`** iterates over the newly scraped articles and checks the database for existing links. It automatically filters out duplicate articles so your database stays clean across multiple scraping runs.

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
| `fastapi` | High-performance async web framework |
| `uvicorn` | ASGI web server to run FastAPI |
| `sqlmodel` | Database ORM and Pydantic validation |
| `jinja2` | HTML template rendering for the UI |
| `aiohttp` | Async HTTP client for scraping |
| `beautifulsoup4` | HTML parsing |
| `pytest` | Test runner |
| `pytest-asyncio` | Async test support for pytest |

---

## Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn main:app --reload

# Open your browser and go to:
# http://127.0.0.1:8000/
```

To run the unit tests:
```bash
pytest test_bbc_scraper.py
```
