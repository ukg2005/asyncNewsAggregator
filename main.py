import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from typing import List

from database import create_db_and_tables, get_session
from models import Article
from bbc_scraper import BBCScraper
from techcrunch_scraper import TechCrunchScraper
from verge_scraper import VergeScraper
from manager import NewsAggregator
from data_handler import DataHandler

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize the database on startup
    create_db_and_tables()
    yield

app = FastAPI(title="Async News Aggregator API", lifespan=lifespan)
templates = Jinja2Templates(directory="templates")

async def run_scraper_task():
    scrapers = [
        BBCScraper(),
        TechCrunchScraper(),
        VergeScraper(),
    ]
    aggregator = NewsAggregator(scrapers)
    results = await aggregator.run_all()
    print(f"Aggregated {len(results)} total articles from all sources.")
    DataHandler.save(results)

@app.post("/scrape", status_code=202)
async def trigger_scrape(background_tasks: BackgroundTasks):
    """Triggers the async scraper in the background."""
    background_tasks.add_task(run_scraper_task)
    return {"message": "Scraping started in the background."}

@app.get("/")
def dashboard(
    request: Request, 
    source: str | None = None, 
    page: int = 1, 
    session: Session = Depends(get_session)
):
    from sqlmodel import func
    limit = 18
    offset = (page - 1) * limit
    
    query = select(Article)
    count_query = select(func.count(Article.id))
    
    if source:
        query = query.where(Article.source == source)
        count_query = count_query.where(Article.source == source)
        
    total_articles = session.exec(count_query).one()
    total_pages = (total_articles + limit - 1) // limit if total_articles > 0 else 1
    
    articles = session.exec(query.order_by(Article.scraped_at.desc()).offset(offset).limit(limit)).all()
    sources = session.exec(select(Article.source).distinct()).all()
    
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={
            "articles": articles,
            "sources": sources,
            "current_source": source,
            "current_page": page,
            "total_pages": total_pages
        }
    )

@app.get("/articles", response_model=List[Article])
def get_articles(skip: int = 0, limit: int = 100, session: Session = Depends(get_session)):
    """Fetch scraped articles from the database."""
    articles = session.exec(select(Article).offset(skip).limit(limit)).all()
    return articles