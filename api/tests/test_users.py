import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.security import hash_password
from api.db.models import User, UserRole


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_login_success(
    client: AsyncClient, admin_user: User
) -> None:
    response = await client.post(
        "/auth/token",
        data={"username": "admin", "password": "secret123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, admin_user: User) -> None:
    response = await client.post(
        "/auth/token",
        data={"username": "admin", "password": "wrongpassword"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_unknown_user(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/token",
        data={"username": "nobody", "password": "whatever"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_inactive_user(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = User(
        username="inactive",
        email="inactive@example.com",
        hashed_password=hash_password("pass"),
        role=UserRole.USER,
        active=False,
    )
    db_session.add(user)
    await db_session.commit()

    response = await client.post(
        "/auth/token",
        data={"username": "inactive", "password": "pass"},
    )
    assert response.status_code == 403


# ---------------------------------------------------------------------------
# List users
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_users_requires_auth(client: AsyncClient) -> None:
    response = await client.get("/users")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_users(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.get("/users", headers=admin_headers)
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 1
    assert users[0]["username"] == "admin"
    assert "hashed_password" not in users[0]


# ---------------------------------------------------------------------------
# Create user
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_create_user(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    payload = {
        "username": "newuser",
        "email": "new@example.com",
        "password": "strongpass",
        "role": "USER",
    }
    response = await client.post("/users", json=payload, headers=admin_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "newuser"
    assert body["email"] == "new@example.com"
    assert body["role"] == "USER"
    assert "hashed_password" not in body


@pytest.mark.asyncio
async def test_create_user_requires_auth(client: AsyncClient) -> None:
    response = await client.post(
        "/users",
        json={"username": "x", "email": "x@x.com", "password": "x"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_user_duplicate_username(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.post(
        "/users",
        json={"username": "admin", "email": "other@example.com", "password": "pass"},
        headers=admin_headers,
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_create_user_duplicate_email(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.post(
        "/users",
        json={"username": "newuser", "email": "admin@example.com", "password": "pass"},
        headers=admin_headers,
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_create_user_invalid_email(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.post(
        "/users",
        json={"username": "x", "email": "not-an-email", "password": "pass"},
        headers=admin_headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Get / update / delete user
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_user(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.get(f"/users/{admin_user.id}", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["username"] == "admin"


@pytest.mark.asyncio
async def test_get_user_not_found(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.get("/users/9999", headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_user_email(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.patch(
        f"/users/{admin_user.id}",
        json={"email": "newemail@example.com"},
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.json()["email"] == "newemail@example.com"


@pytest.mark.asyncio
async def test_update_user_role(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    user = User(
        username="regular",
        email="regular@example.com",
        hashed_password=hash_password("pass"),
        role=UserRole.USER,
        active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    response = await client.patch(
        f"/users/{user.id}",
        json={"role": "ADMIN"},
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.json()["role"] == "ADMIN"


@pytest.mark.asyncio
async def test_update_user_not_found(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.patch(
        "/users/9999", json={"email": "x@x.com"}, headers=admin_headers
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_user(
    client: AsyncClient,
    admin_user: User,
    admin_headers: dict,
    db_session: AsyncSession,
) -> None:
    user = User(
        username="todelete",
        email="delete@example.com",
        hashed_password=hash_password("pass"),
        role=UserRole.USER,
        active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    response = await client.delete(f"/users/{user.id}", headers=admin_headers)
    assert response.status_code == 204

    response = await client.get(f"/users/{user.id}", headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_user_not_found(
    client: AsyncClient, admin_user: User, admin_headers: dict
) -> None:
    response = await client.delete("/users/9999", headers=admin_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_non_admin_cannot_list_users(
    client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """A regular USER role gets 403 on protected endpoints."""
    from api.core.security import create_access_token

    user = User(
        username="regular",
        email="regular@example.com",
        hashed_password=hash_password("pass"),
        role=UserRole.USER,
        active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    token = create_access_token(subject=user.username, role=user.role.value)
    response = await client.get("/users", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
