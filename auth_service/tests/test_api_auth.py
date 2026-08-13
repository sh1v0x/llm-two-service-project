USER = {"email": "ivanov@email.com", "password": "secret123"}


async def test_register_success(client):
    response = await client.post("/auth/register", json=USER)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == USER["email"]
    assert body["role"] == "user"
    assert "id" in body
    assert "password_hash" not in body


async def test_register_duplicate_email_returns_409(client):
    assert (await client.post("/auth/register", json=USER)).status_code == 201
    response = await client.post("/auth/register", json=USER)
    assert response.status_code == 409


async def test_login_success_returns_jwt(client):
    await client.post("/auth/register", json=USER)
    response = await client.post("/auth/login", json=USER)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].count(".") == 2


async def test_login_wrong_password_returns_401(client):
    await client.post("/auth/register", json=USER)
    response = await client.post(
        "/auth/login", json={"email": USER["email"], "password": "wrong_pass"}
    )
    assert response.status_code == 401


async def test_login_unknown_user_returns_401(client):
    response = await client.post("/auth/login", json=USER)
    assert response.status_code == 401


async def test_me_success(client):
    await client.post("/auth/register", json=USER)
    token = (await client.post("/auth/login", json=USER)).json()["access_token"]
    response = await client.get(
        "/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == USER["email"]


async def test_me_without_token_returns_401(client):
    response = await client.get("/auth/me")
    assert response.status_code == 401


async def test_me_with_invalid_token_returns_401(client):
    response = await client.get(
        "/auth/me", headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert response.status_code == 401


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
