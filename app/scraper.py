import aiohttp
from bs4 import BeautifulSoup
import re
import logging
from app.db import AsyncSessionLocal
from app.models import CrawlResult
from app.config import LOG_FILE

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
CONTACT_KEYWORDS = ["contact", "about", "support", "info", "contacts", "team"]

logger = logging.getLogger("scraper")
logger.setLevel(logging.INFO)
fh = logging.FileHandler(LOG_FILE)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)


async def find_contact_pages(domain: str):
    urls = []
    base_url = f"http://{domain}"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(base_url, timeout=10) as resp:
                html = await resp.text()
                soup = BeautifulSoup(html, "lxml")
                for a in soup.find_all("a", href=True):
                    href = a["href"].lower()
                    if any(k in href for k in CONTACT_KEYWORDS):
                        if href.startswith("/"):
                            href = base_url + href
                        urls.append(href)
        except Exception as e:
            logger.warning(f"{domain} main page error: {e}")
    return urls


async def parse_domain_contact_pages(domain: str):
    emails = set()
    base_url = f"http://{domain}"

    # 1. Парсим главную страницу
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(base_url, timeout=10) as resp:
                html = await resp.text()
                emails.update(EMAIL_REGEX.findall(html))
        except Exception as e:
            logger.warning(f"{domain} main page error: {e}")

    # 2. Парсим контактные страницы
    pages = await find_contact_pages(domain)
    async with aiohttp.ClientSession() as session:
        for url in pages:
            try:
                async with session.get(url, timeout=10) as resp:
                    html = await resp.text()
                    emails.update(EMAIL_REGEX.findall(html))
            except Exception as e:
                logger.warning(f"{domain} page {url} fetch error: {e}")

    # сохраняем в БД
    async with AsyncSessionLocal() as session:
        obj = CrawlResult(domain=domain, emails=list(emails))
        session.add(obj)
        try:
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"DB error for {domain}: {e}")

    logger.info(f"{domain} -> {','.join(emails) if emails else 'no emails found'}")
    return {"domain": domain, "emails": list(emails)}
