from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime

class Article(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    link: str = Field(index=True, unique=True)
    source: str
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
