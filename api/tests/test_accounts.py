import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import User, XAccount


@pytest.mark.asyncio
async def test_list_accounts_requires_auth(client: AsyncClient) -> None:
    response = await client.get("/accounts")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_accounts_empty(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.get("/accounts", headers=admin_headers)
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_create_account(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    payload = {"username": "elonmusk", "display_name": "Elon Musk", "active": True}
    response = await client.post("/accounts", json=payload, headers=admin_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "elonmusk"
    assert body["display_name"] == "Elon Musk"
    assert body["active"] is True
    assert "id" in body
    assert "created_at" in body


@pytest.mark.asyncio
async def test_create_account_requires_auth(client: AsyncClient) -> None:
    response = await client.post("/accounts", json={"username": "test"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_account_duplicate(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    account = XAccount(username="duplicate")
    db_session.add(account)
    await db_session.commit()

    response = await client.post(
        "/accounts", json={"username": "duplicate"}, headers=admin_headers
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_get_account(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    account = XAccount(username="testaccount", display_name="Test")
    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)

    response = await client.get(f"/accounts/{account.id}", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["username"] == "testaccount"


@pytest.mark.asyncio
async def test_get_account_not_found(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.get("/accounts/9999", headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_account_requires_auth(client: AsyncClient) -> None:
    response = await client.get("/accounts/1")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_account(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    account = XAccount(username="updateme", active=True)
    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)

    response = await client.patch(
        f"/accounts/{account.id}",
        json={"display_name": "Updated Name", "active": False},
        headers=admin_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["display_name"] == "Updated Name"
    assert body["active"] is False


@pytest.mark.asyncio
async def test_update_account_not_found(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.patch("/accounts/9999", json={"active": False}, headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_account(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    account = XAccount(username="deleteme")
    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)

    response = await client.delete(f"/accounts/{account.id}", headers=admin_headers)
    assert response.status_code == 204

    # Verify it's gone
    response = await client.get(f"/accounts/{account.id}", headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_account_not_found(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.delete("/accounts/9999", headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_accounts_returns_all(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    for name in ["user_a", "user_b", "user_c"]:
        db_session.add(XAccount(username=name))
    await db_session.commit()

    response = await client.get("/accounts", headers=admin_headers)
    assert response.status_code == 200
    assert len(response.json()) == 3
