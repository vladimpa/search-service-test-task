import csv
import io
import re
from datetime import datetime
from typing import List, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document
from app.database import async_session_factory
import app.elastic as es


def parse_rubrics(rubrics_str: str) -> List[str]:
    """Parse rubrics string like "['VK-123', 'VK-456']" into a list."""
    # Remove brackets and quotes, split by comma
    rubrics_str = rubrics_str.strip()
    if rubrics_str.startswith("[") and rubrics_str.endswith("]"):
        rubrics_str = rubrics_str[1:-1]

    # Split by comma and clean up
    rubrics = []
    for item in rubrics_str.split(","):
        item = item.strip().strip("'\"").strip()
        if item:
            rubrics.append(item)
    return rubrics


def parse_csv_content(content: str) -> List[dict]:
    """Parse CSV content into a list of document dicts."""
    reader = csv.reader(io.StringIO(content), delimiter=",", quotechar='"')
    headers = next(reader, None)  # Skip header

    documents = []
    for row_idx, row in enumerate(reader, start=1):
        if len(row) < 3:
            continue

        text = row[0]
        created_date_str = row[1].strip()
        rubrics_str = row[2]

        # Parse created_date
        try:
            created_date = datetime.strptime(created_date_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            try:
                created_date = datetime.strptime(created_date_str, "%Y-%m-%d %H:%M:%S.%f")
            except ValueError:
                continue

        # Parse rubrics
        rubrics = parse_rubrics(rubrics_str)

        documents.append({
            "id": row_idx,
            "rubrics": rubrics,
            "text": text,
            "created_date": created_date,
        })

    return documents


async def load_data(csv_path: str):
    """Load data from CSV file into DB and ES if DB is empty."""
    # Check if DB already has data
    async with async_session_factory() as session:
        result = await session.execute(select(func.count(Document.id)))
        count = result.scalar()
        if count > 0:
            print(f"Database already has {count} documents, skipping seed.")
            return

    # Read CSV file
    with open(csv_path, "r", encoding="utf-8") as f:
        content = f.read()

    documents = parse_csv_content(content)
    print(f"Parsed {len(documents)} documents from CSV.")

    # Batch insert into DB
    batch_size = 100
    async with async_session_factory() as session:
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            for doc in batch:
                session.add(Document(**doc))
            await session.commit()
        print(f"Inserted {len(documents)} documents into database.")

    # Bulk index into ES
    es_docs = [{"id": doc["id"], "text": doc["text"]} for doc in documents]
    await es.bulk_index(es_docs)
    print(f"Indexed {len(es_docs)} documents into Elasticsearch.")