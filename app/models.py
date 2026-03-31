from sqlalchemy import Column, Integer, String, ARRAY
from app.db import Base

class CrawlResult(Base):
    __tablename__ = "crawl_results"

    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String, unique=True, index=True, nullable=False)
    emails = Column(ARRAY(String), default=[])
