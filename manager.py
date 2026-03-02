import aiohttp
import asyncio
import logging

class NewsAggregator():
    def __init__(self, scrapers):
        self.scrapers = scrapers
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def run_all(self):
        async with aiohttp.ClientSession() as session:
            tasks = [scraper.run(session) for scraper in self.scrapers]
            all_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            final_results = []
            for i, result in enumerate(all_results):
                if isinstance(result, list):
                    final_results.extend(result)
                else:
                    logging.error("A scraper %s failed: %s", i, result)
            return final_results