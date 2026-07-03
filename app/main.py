import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.elastic import init_es, close_es
from app.routers import documents as documents_router
from app.seed import load_data
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_es()
    await init_db()

    # Load seed data if needed
    csv_path = settings.csv_path
    if os.path.exists(csv_path):
        await load_data(csv_path)
    else:
        print(f"CSV file not found at {csv_path}, skipping seed.")

    yield

    # Shutdown
    await close_es()


app = FastAPI(
    title="Search Service",
    description="Простой поисковик по текстам документов. Хранит данные в PostgreSQL, поисковый индекс в Elasticsearch.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(documents_router.router)