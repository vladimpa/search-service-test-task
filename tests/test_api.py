import pytest
from httpx import AsyncClient


class TestSearch:
    """Tests for the search endpoint."""

    @pytest.mark.asyncio
    async def test_search_found(self, client: AsyncClient):
        """Search should return matching documents sorted by created_date."""
        response = await client.get("/api/search", params={"q": "автомобили"})
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "total" in data
        assert data["total"] > 0
        # All results should have 'автомобили' in text (our mock returns all)
        assert len(data["results"]) == 4

    @pytest.mark.asyncio
    async def test_search_response_structure(self, client: AsyncClient):
        """Response should contain proper DocumentOut structure."""
        response = await client.get("/api/search", params={"q": "тестовый"})
        assert response.status_code == 200
        data = response.json()
        doc = data["results"][0]
        assert "id" in doc
        assert "text" in doc
        assert "rubrics" in doc
        assert "created_date" in doc
        assert isinstance(doc["rubrics"], list)
        assert isinstance(doc["id"], int)

    @pytest.mark.asyncio
    async def test_search_sorted_by_date(self, client: AsyncClient):
        """Results should be sorted by created_date ascending."""
        response = await client.get("/api/search", params={"q": "документ"})
        assert response.status_code == 200
        data = response.json()
        if len(data["results"]) > 1:
            dates = [r["created_date"] for r in data["results"]]
            assert dates == sorted(dates)

    @pytest.mark.asyncio
    async def test_search_no_query(self, client: AsyncClient):
        """Request without query should return 422."""
        response = await client.get("/api/search")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_search_empty_query(self, client: AsyncClient):
        """Request with empty query should return 422."""
        response = await client.get("/api/search", params={"q": ""})
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_search_limit_20(self, client: AsyncClient):
        """Search should return at most 20 results."""
        response = await client.get("/api/search", params={"q": "документ"})
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) <= 20


class TestDelete:
    """Tests for the delete endpoint."""

    @pytest.mark.asyncio
    async def test_delete_existing(self, client: AsyncClient):
        """Deleting an existing document should return 204."""
        response = await client.delete("/api/documents/1")
        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_not_found(self, client: AsyncClient):
        """Deleting a non-existing document should return 404."""
        response = await client.delete("/api/documents/999")
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_delete_invalid_id(self, client: AsyncClient):
        """Deleting with invalid ID should return 422."""
        response = await client.delete("/api/documents/abc")
        assert response.status_code == 422