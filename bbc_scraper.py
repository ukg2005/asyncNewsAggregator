from bs4 import BeautifulSoup
from base_scraper import BaseScraper
from urllib.parse import urljoin

class BBCScraper(BaseScraper):
    def __init__(self):
        super().__init__(base_url='https://www.bbc.com/news/')
        self.logger.info('Intialized BBC scraper')
    
    async def parse(self, html):
        self.logger.info('Parsing BBC is underway....')
        soup = BeautifulSoup(html, 'html.parser')
        
        articles = soup.find_all('div', {'data-testid': 'dundee-card'})
        for article in articles:
            headline_el = article.find('h2', {'data-testid': 'card-headline'})
            title = headline_el.get_text(strip=True) if headline_el else None
            
            link_el = article.find('a', {'data-testid': 'internal-link'})
            link = urljoin(self.base_url, str(link_el['href'])) if link_el and link_el.get('href') else None
        
            if title and len(title) > 5:
                result = {
                    'Title': title,
                    'Link': link,
                    'Source': 'BBC News'
                }
                self._results.append(result)
        
        self.logger.info('%s articles scraped.', len(self._results))
        return self._results


    