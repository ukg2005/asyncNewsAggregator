import logging
import asyncio
from decorators import retry

logging.basicConfig(
    filename='scraper.log',
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
)

class BaseScraper:
    def __init__(self, base_url, concurrent_limit=5, timeout=10):
        self.base_url = base_url
        self._results = []
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self._semaphore = asyncio.Semaphore(concurrent_limit)
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @retry(max_attempts=4)
    async def fetch(self, url, session):
        async with self._semaphore:
            async with session.get(url, headers=self.headers, timeout=self.timeout) as response:
                response.raise_for_status()
                html = await response.text()
                self.logger.info('Fetched %s', url)
                return html
    
    async def parse(self, html):
        """Override this method in subclasses to parse HTML content."""
        raise NotImplementedError("Subclasses must implement parse method")
    
    async def run(self, session):
        html = await self.fetch(self.base_url, session)
        if html:
            return await self.parse(html)
        return []
    