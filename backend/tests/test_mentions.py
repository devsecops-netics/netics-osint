import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
def mock_db():
    db = MagicMock()
    db["mentions"].find_one = AsyncMock(return_value=None)
    db["mentions"].count_documents = AsyncMock(return_value=0)
    return db


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_list_mentions_empty():
    with patch("app.services.mention_repo.list_mentions", new_callable=AsyncMock) as mock_list:
        mock_list.return_value = ([], 0)
        with patch("app.core.database.get_db"):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
                resp = await client.get("/api/v1/mentions")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


@pytest.mark.asyncio
async def test_nl_query_returns_answer():
    with patch("app.services.mention_repo.list_mentions", new_callable=AsyncMock) as mock_list:
        mock_list.return_value = ([], 0)
        with patch("app.services.ai_service.nl_query", new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = "No hay menciones recientes relevantes."
            with patch("app.core.database.get_db"):
                async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
                    resp = await client.post("/api/v1/mentions/query", json={"query": "¿Cómo está el sentimiento?"})
    assert resp.status_code == 200
    assert "answer" in resp.json()
