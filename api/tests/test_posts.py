from unittest.mock import MagicMock

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_list_posts_empty(client: AsyncClient, mock_qdrant: MagicMock) -> None:
    """Returns empty list when Qdrant has no points."""
    mock_qdrant.scroll.return_value = ([], None)
    mock_qdrant.count.return_value = MagicMock(count=0)

    response = await client.get("/posts")

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["limit"] == 20


@pytest.mark.asyncio
async def test_list_posts_with_data(client: AsyncClient, mock_qdrant: MagicMock) -> None:
    """Returns posts from Qdrant with correct shape."""
    point = MagicMock()
    point.id = "abc-123"
    point.payload = {
        "x_id": "1234567890",
        "account_username": "elonmusk",
        "content": "Hello world",
        "chunk_text": "Hello world",
        "chunk_index": 0,
        "posted_at": "2024-01-01T10:00:00",
        "likes": 42,
        "retweets": 5,
        "replies": 3,
    }
    mock_qdrant.scroll.return_value = ([point], None)
    mock_qdrant.count.return_value = MagicMock(count=1)

    response = await client.get("/posts")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["id"] == "abc-123"
    assert item["payload"]["account_username"] == "elonmusk"
    assert item["payload"]["likes"] == 42


@pytest.mark.asyncio
async def test_list_posts_custom_limit(client: AsyncClient, mock_qdrant: MagicMock) -> None:
    """The limit query param is forwarded to Qdrant scroll."""
    mock_qdrant.scroll.return_value = ([], None)
    mock_qdrant.count.return_value = MagicMock(count=0)

    response = await client.get("/posts?limit=50")

    assert response.status_code == 200
    assert response.json()["limit"] == 50
    _, kwargs = mock_qdrant.scroll.call_args
    assert kwargs.get("limit") == 50 or mock_qdrant.scroll.call_args[0][1] == 50


@pytest.mark.asyncio
async def test_list_posts_limit_validation(client: AsyncClient) -> None:
    """limit must be between 1 and 100."""
    response = await client.get("/posts?limit=0")
    assert response.status_code == 422

    response = await client.get("/posts?limit=101")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_posts_qdrant_unavailable(client: AsyncClient, mock_qdrant: MagicMock) -> None:
    """Returns 503 when Qdrant raises an exception."""
    mock_qdrant.scroll.side_effect = Exception("connection refused")

    response = await client.get("/posts")

    assert response.status_code == 503


@pytest.mark.asyncio
async def test_list_posts_is_public(client: AsyncClient, mock_qdrant: MagicMock) -> None:
    """No auth header needed — endpoint is public."""
    response = await client.get("/posts")
    assert response.status_code != 401
