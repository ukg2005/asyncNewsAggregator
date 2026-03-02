from urllib.parse import urljoin
from bs4 import BeautifulSoup
from base_scraper import BaseScraper

class VergeScraper(BaseScraper):
    def __init__(self):
        super().__init__('https://www.theverge.com/')
        self.logger.info('Intialized Verge Scraper.')
    
    async def parse(self, html):
        self.logger.info('Parsing Verge underway...')
        soup = BeautifulSoup(html, 'html.parser')
        
        articles = soup.find_all('div', class_='duet--content-cards--content-card')
        for article in articles:
            link_el = article.select_one('a')
            if link_el:
                title = link_el.get_text(strip=True)
                link = urljoin(self.base_url, str(link_el.get('href'))) if link_el and link_el.get('href') else None
            
                if title and len(title) > 5:
                    item = {
                        'Title': title,
                        'Link': link,
                        'Source': 'The Verge'
                    }
                    self._results.append(item)

        self.logger.info('%s articles scraped.', len(self._results))
        return self._results
            