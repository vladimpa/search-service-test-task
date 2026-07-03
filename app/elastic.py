from typing import List, Optional

from elasticsearch import AsyncElasticsearch

from app.config import settings


es_client: Optional[AsyncElasticsearch] = None


async def get_es() -> AsyncElasticsearch:
    return es_client


async def init_es():
    global es_client
    es_client = AsyncElasticsearch(hosts=[settings.elasticsearch_url])

    # Wait for ES to be ready
    await es_client.info()

    # Create index if not exists
    index_name = "documents"
    exists = await es_client.indices.exists(index=index_name)
    if not exists:
        await es_client.indices.create(
            index=index_name,
            body={
                "settings": {
                    "number_of_shards": 1,
                    "number_of_replicas": 0,
                },
                "mappings": {
                    "properties": {
                        "id": {"type": "integer"},
                        "text": {"type": "text", "analyzer": "standard"},
                    }
                },
            },
        )


async def close_es():
    global es_client
    if es_client:
        await es_client.close()
        es_client = None


async def index_document(doc_id: int, text: str):
    await es_client.index(
        index="documents",
        id=doc_id,
        body={"id": doc_id, "text": text},
        refresh="wait_for",
    )


async def search_documents(query: str, size: int = 20) -> List[int]:
    response = await es_client.search(
        index="documents",
        body={
            "query": {
                "match": {
                    "text": query,
                }
            },
            "size": size,
        },
    )
    return [int(hit["_source"]["id"]) for hit in response["hits"]["hits"]]


async def delete_document(doc_id: int):
    await es_client.delete(index="documents", id=doc_id, ignore=[404])


async def bulk_index(documents: List[dict]):
    """Bulk index documents. Each dict should have 'id' and 'text' keys."""
    if not documents:
        return

    body = []
    for doc in documents:
        body.append({"index": {"_index": "documents", "_id": doc["id"]}})
        body.append({"id": doc["id"], "text": doc["text"]})

    await es_client.bulk(body=body, refresh="wait_for")