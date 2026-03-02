import logging
from bs4 import BeautifulSoup
import json
from datetime import datetime
from urllib.parse import urljoin
import asyncio
import aiohttp
import random

logging.basicConfig(
    filename='scraper/scraper.log',
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
)

parse_products_file = 'scraper/extracted.json'
items = []
MAX_RETRIES = 4
BASE_DELAY = 1.0
CONCURRENT_LIMIT = 5
semaphore = asyncio.Semaphore(CONCURRENT_LIMIT)

async def fetch_url(url, session):
    delay = BASE_DELAY
    for attempt in range(MAX_RETRIES + 1):
        try:
            async with semaphore:
                async with session.get(url) as response:
                    response.raise_for_status()
                    html = await response.text()
                    logging.info('Fetched %s (%s)', url, response.status)
                    return BeautifulSoup(html, 'html.parser')
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            logging.warning('Attempt %s failed for %s: %s - retrying in %s', attempt, url, e, delay)
            await asyncio.sleep(delay + random.random())
            delay *= 2
    logging.error('Giving up on %s after %s attempts', url, MAX_RETRIES)
    return None

async def fetch_all(urls):
    soups = []
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_url(url, session) for url in urls]
        for result in await asyncio.gather(*tasks):
            if result:
                soups.append(result)
    logging.info('Fetched %s pages asynchronously', len(soups))
    return soups

def parse_products(soup): 
    products = soup.find_all('article', class_='product_pod')

    for product in products:
        h3 = product.find('h3')
        if h3 and h3.a and h3.a.get('title'):
            title = h3.a['title']
        else:
            title = 'Unknown'
            logging.warning('Product with missing Title: %s', product)
        
        price = product.find('p', class_='price_color')
        if price:
            price = price.text.strip()
        else:
            price = 'Unknown'
            logging.warning('Product with missing Price: %s', product)
        
        availability = product.find('p', class_='instock availability')
        if availability:
            availability = " ".join(availability.get_text(strip=True).split())
        else:
            availability = 'Unknown'
            logging.error('Product with missing Availability: %s', product)
        
        item = {
            'title': title,
            'price': price,
            'availability': availability
        }
        
        items.append(item)

def fetch_next_page_url(soup, current_url):
    next_li = soup.find('li', class_='next')
    if not next_li:
        logging.warning('No more pages left to crawl.')
        return None
    relative_path = next_li.a['href']
    logging.info('Next page: "%s"', relative_path)
    return urljoin(current_url, relative_path)

def parse_all(soups):
    for soup in soups:
        parse_products(soup) 

def save_data(items):
    data = {'scraped_at': datetime.now().isoformat(), 'items': items}
    with open(parse_products_file, 'w', encoding='utf-8') as fp:
        json.dump(data, fp, indent=2, ensure_ascii=False)
    logging.info('Products successfully parsed and saved to "%s".', parse_products_file)

async def collect_all_urls(start_url):
    urls = []
    url = start_url
    async with aiohttp.ClientSession() as session:
        while url:
            urls.append(url)
            soup = await fetch_url(url, session)
            if not soup:
                return None
            url = fetch_next_page_url(soup, url)
    logging.info('Collected %s urls', len(urls))
    return urls

async def main():
    start_url = "https://books.toscrape.com/catalogue/category/books_1/index.html"
    urls = await collect_all_urls(start_url)
    soups = await fetch_all(urls)
    parse_all(soups)
    save_data(items)

if __name__ == '__main__':
    asyncio.run(main())

