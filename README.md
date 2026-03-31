# Scraper Project

Production-ready scraper project:

- FastAPI for API
- Celery + Redis for task queue
- PostgreSQL via SQLAlchemy async
- Docker + docker-compose ready
- Supports large domain files
- Logging to logs/scraper.log

## Endpoints

- POST `/scrape/` — JSON: `{"domains":["example.com","test.com"]}`
- POST `/scrape_file/` — Upload a file with one domain per line

## Run

```bash
docker-compose up --build