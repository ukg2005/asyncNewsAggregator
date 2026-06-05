import pytest
from bbc_scraper import BBCScraper

@pytest.mark.asyncio
async def test_bbc_scraper():
    scraper = BBCScraper()
    fake_html = """
    <div data-testid="dundee-card">
        <h2 data-testid="card-headline">Test Headline</h2>
        <a href="/news/test" data-testid="internal-link"></a>
    </div>
    """
    
    results = await scraper.parse(fake_html)
    assert len(results) == 1
    assert results[0]['Title'] == 'Test Headline'
    assert results[0]['Link'] == 'https://www.bbc.com/news/test'

    assert results[0]['Title'] == 'Test Headline'
    assert 'https://www.bbc.com/' in results[0]['Link']