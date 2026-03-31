from pydantic import BaseModel
from typing import List

class CrawlResultSchema(BaseModel):
    domain: str
    emails: List[str]

    class Config:
        orm_mode = True
