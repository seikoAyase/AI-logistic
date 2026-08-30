import uuid
import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app


@pytest.mark.asyncio
async def test_register_and_login_async():
    # Генерируем уникальный email для каждого прогона теста
    unique_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    raw_password = "strong_password123"

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        
        # 1. Тестируем асинхронную регистрацию
        response = await ac.post("/api/auth/register", json={
            "email": unique_email,
            "password": raw_password,
            "full_name": "Async Tester"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == unique_email
        assert "id" in data
        
        # 2. Тестируем асинхронный логин
        login_res = await ac.post("/api/auth/login", data={
            "username": unique_email,
            "password": raw_password,
        })
        assert login_res.status_code == 200
        token_data = login_res.json()
        assert "access_token" in token_data
        assert token_data["token_type"].lower() == "bearer"

        # 3. Тестируем защищенный эндпоинт /me с токеном
        token = token_data["access_token"]
        me_res = await ac.get("/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert me_res.status_code == 200
        assert me_res.json()["email"] == unique_email