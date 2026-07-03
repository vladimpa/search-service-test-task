from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.elastic import get_es
from app.schemas import DocumentOut, SearchResponse
import app.crud as crud
from elasticsearch import AsyncElasticsearch

router = APIRouter()


@router.get("/api/search", response_model=SearchResponse)
async def search_documents(
    q: str = Query(..., min_length=1, description="Поисковый запрос"),
    db: AsyncSession = Depends(get_db),
    es_client: AsyncElasticsearch = Depends(get_es),
):
    """Поиск документов по тексту. Возвращает первые 20 результатов, отсортированных по дате создания."""
    results = await crud.search_documents(db, q, limit=20)
    return SearchResponse(results=results, total=len(results))


@router.delete("/api/documents/{doc_id}", status_code=204)
async def delete_document(
    doc_id: int,
    db: AsyncSession = Depends(get_db),
    es_client: AsyncElasticsearch = Depends(get_es),
):
    """Удаление документа по ID из БД и поискового индекса."""
    deleted = await crud.delete_document(db, doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")
    return None