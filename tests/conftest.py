import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.elastic import get_es, init_es, close_es, es_client
from app.main import app
from app.models import Document
from app.seed import parse_csv_content


# Test CSV data
TEST_CSV = """text,created_date,rubrics
"Первый тестовый документ про автомобили",2019-01-01 12:00:00,"['VK-111', 'VK-222']"
"Второй документ про программирование на Python",2019-02-01 12:00:00,"['VK-333', 'VK-444']"
"Третий документ про путешествия и отдых",2019-03-01 12:00:00,"['VK-555', 'VK-666']"
"Документ про автомобили и ремонт",2019-04-01 12:00:00,"['VK-777', 'VK-888']"
"""


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a fresh SQLite database for each test."""
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # Insert test data
        documents = parse_csv_content(TEST_CSV)
        for doc in documents:
            session.add(Document(**doc))
        await session.commit()

        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create a test client with mocked DB and ES."""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    # Mock ES - return all document IDs for any query
    class MockES:
        async def search(self, *args, **kwargs):
            return {
                "hits": {
                    "hits": [
                        {"_source": {"id": 1}},
                        {"_source": {"id": 2}},
                        {"_source": {"id": 3}},
                        {"_source": {"id": 4}},
                    ]
                }
            }

        async def delete(self, *args, **kwargs):
            return None

        async def info(self):
            return {"version": {"number": "8.11.0"}}

        async def indices(self):
            return self

        async def exists(self, *args, **kwargs):
            return True

        async def create(self, *args, **kwargs):
            return None

        async def close(self):
            return None

    mock_es = MockES()

    async def override_get_es():
        return mock_es

    app.dependency_overrides[get_es] = override_get_es

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()