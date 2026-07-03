from typing import List

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document
from app.schemas import DocumentOut
import app.elastic as es


async def search_documents(
    db: AsyncSession, query: str, limit: int = 20
) -> List[DocumentOut]:
    # Search in ES
    doc_ids = await es.search_documents(query, size=limit)

    if not doc_ids:
        return []

    # Fetch from DB
    stmt = select(Document).where(Document.id.in_(doc_ids)).order_by(Document.created_date)
    result = await db.execute(stmt)
    documents = result.scalars().all()

    # Convert to Pydantic
    return [DocumentOut.model_validate(doc) for doc in documents]


async def delete_document(db: AsyncSession, doc_id: int) -> bool:
    # Check if document exists in DB
    stmt = select(Document).where(Document.id == doc_id)
    result = await db.execute(stmt)
    document = result.scalar_one_or_none()

    if not document:
        return False

    # Delete from DB
    stmt = delete(Document).where(Document.id == doc_id)
    await db.execute(stmt)
    await db.commit()

    # Delete from ES
    await es.delete_document(doc_id)

    return True