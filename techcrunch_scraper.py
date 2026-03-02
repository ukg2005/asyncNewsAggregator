from bs4 import BeautifulSoup
from base_scraper import BaseScraper

class TechCrunchScraper(BaseScraper):
    def __init__(self):
        super().__init__('https://www.techcrunch.com/')
        self.logger.info('Intialized Techcrunch scraper.')
    
    async def parse(self, html):
        self.logger.info('Parsing Techcrunch underway...')
        soup = BeautifulSoup(html, 'html.parser')
        
        articles = soup.find_all('div', class_='wp-block-techcrunch-card')
        for article in articles:
            link_el = article.select_one('h3.loop-card__title a')
            if link_el:
                title = link_el.get_text(strip=True)
                link = link_el.get('href')

                if title and len(title) > 5:
                    item = {
                        'Title': title,
                        'Link': link,
                        'Source': 'TechCrunch'
                    }
                    self._results.append(item)
                
        self.logger.info('%s articles scraped.', len(self._results))
        return self._results