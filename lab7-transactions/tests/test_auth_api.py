from fastapi.testclient import TestClient


def register(client: TestClient, email: str = "auth@example.com", password: str = "secret123"):
    return client.post(
        "/auth/register",
        json={"name": "Auth User", "email": email, "age": 25, "password": password},
    )


def login(client: TestClient, email: str = "auth@example.com", password: str = "secret123"):
    return client.post("/auth/login", data={"username": email, "password": password})


def test_register_201(client: TestClient):
    response = register(client)
    assert response.status_code == 201
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()


def test_register_409_duplicate(client: TestClient):
    register(client)
    response = register(client)
    assert response.status_code == 409


def test_register_422_short_password(client: TestClient):
    response = client.post(
        "/auth/register",
        json={"name": "Auth User", "email": "a@e.com", "age": 25, "password": "short"},
    )
    assert response.status_code == 422


def test_login_200_returns_token(client: TestClient):
    register(client)
    response = login(client)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_401_wrong_password(client: TestClient):
    register(client)
    response = login(client, password="wrongpass123")
    assert response.status_code == 401


def test_me_200_with_token(client: TestClient):
    register(client)
    token = login(client).json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "auth@example.com"


def test_me_401_without_token(client: TestClient):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_401_invalid_token(client: TestClient):
    response = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert response.status_code == 401