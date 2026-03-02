from bbc_scraper import BBCScraper
import asyncio
from manager import NewsAggregator
from techcrunch_scraper import TechCrunchScraper
from data_handler import DataHandler
from verge_scraper import VergeScraper

async def test():
    scraper = [
        BBCScraper(),
        TechCrunchScraper(),
        VergeScraper(),
    ]
    
    aggregator = NewsAggregator(scraper)
    results = await aggregator.run_all()
    print(f"Aggregated {len(results)} total articles from all sources.")
    DataHandler.save(results)

if __name__ == '__main__':
    asyncio.run(test())