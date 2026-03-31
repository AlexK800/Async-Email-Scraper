from app.celery_app import celery_app
from app.scraper import parse_domain_contact_pages
from app.db import AsyncSessionLocal
from app.models import CrawlResult
import asyncio

@celery_app.task
def crawl(domain: str):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # получаем email с главной + контактных страниц
    emails = loop.run_until_complete(parse_domain_contact_pages(domain))

    # сохраняем в БД (дополнительно для безопасности)
    async def save():
        async with AsyncSessionLocal() as session:
            obj = CrawlResult(domain=domain, emails=emails)
            session.add(obj)
            await session.commit()

    loop.run_until_complete(save())
    return {"domain": domain, "emails": emails}
