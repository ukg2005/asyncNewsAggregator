import logging
from models import Article
from database import engine
from sqlmodel import Session, select

class DataHandler():
    @staticmethod
    def save(articles):
        saved_count = 0
        with Session(engine) as session:
            for item in articles:
                # Check if article already exists by link
                existing = session.exec(select(Article).where(Article.link == item.get("Link"))).first()
                if not existing:
                    article = Article(
                        title=item.get("Title"),
                        link=item.get("Link"),
                        source=item.get("Source")
                    )
                    session.add(article)
                    saved_count += 1
            session.commit()
        
        logging.info(f'Successfully saved {saved_count} new articles to the database.')
        print(f'Successfully saved {saved_count} new articles to the database.')