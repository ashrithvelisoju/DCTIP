import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "username": "testuser", "email": "test@example.com", "password": "secret123", "role": "analyst"
    })
    assert resp.status_code == 201
    assert resp.json()["username"] == "testuser"
    assert resp.json()["role"] == "analyst"

    resp = await client.post("/api/v1/auth/login", json={"username": "testuser", "password": "secret123"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["access_token"]
    assert data["role"] == "analyst"


@pytest.mark.asyncio
async def test_duplicate_username(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "username": "dup", "email": "dup@example.com", "password": "pass"
    })
    resp = await client.post("/api/v1/auth/register", json={
        "username": "dup", "email": "dup2@example.com", "password": "pass"
    })
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_invalid_login(client: AsyncClient):
    resp = await client.post("/api/v1/auth/login", json={"username": "noone", "password": "wrong"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_list_users(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "username": "admin1", "email": "admin@example.com", "password": "pass", "role": "admin"
    })
    resp = await client.get("/api/v1/auth/users", headers=HEADERS)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1
