from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
import io
from app.db import AsyncSessionLocal
from app.tasks import crawl

app = FastAPI(title="Scraper API")

# --- Эндпоинт для JSON ---
@app.post("/scrape/")
async def scrape_domains(domains: list[str]):
    count = 0
    for domain in domains:
        crawl.delay(domain)
        count += 1
    return {"status": "tasks submitted", "count": count}

# --- Эндпоинт для загрузки файла с доменами ---
@app.post("/scrape_file/")
async def scrape_file(file: UploadFile = File(...)):
    text = await file.read()
    domains = [line.strip() for line in text.decode().splitlines() if line.strip()]
    count = 0
    for domain in domains:
        crawl.delay(domain)
        count += 1
    return {"status": "tasks submitted", "count": count}

# --- Новый эндпоинт для скачивания результатов ---
@app.get("/download_results/")
async def download_results():
    """
    Возвращает файл .txt с доменами и собранными email
    Формат: domain: email1,email2,...
    """
    output = io.StringIO()
    async with AsyncSessionLocal() as session:
        results = await session.execute("SELECT domain, emails FROM crawl_results")
        for domain, emails in results:
            line = f"{domain}: {','.join(emails) if emails else ''}\n"
            output.write(line)

    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/plain",
        headers={"Content-Disposition": "attachment; filename=results.txt"}
    )
