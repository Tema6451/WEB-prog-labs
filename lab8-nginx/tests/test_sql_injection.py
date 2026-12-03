from fastapi.testclient import TestClient


def test_login_injection_does_not_bypass(client: TestClient):
    client.post(
        "/auth/register",
        json={"name": "Victim", "email": "victim@example.com", "age": 25, "password": "secret123"},
    )
    response = client.post(
        "/auth/login", data={"username": "' OR '1'='1", "password": "anything"}
    )
    assert response.status_code == 401


def test_title_injection_stored_as_literal(client: TestClient):
    uid = client.post(
        "/users", json={"name": "Author", "email": "author@example.com", "age": 30}
    ).json()["id"]
    payload = "'; DROP TABLE posts; --"
    created = client.post(
        "/posts/bulk", json={"user_id": uid, "posts": [{"title": payload, "body": "b"}]}
    )
    assert created.status_code == 201
    assert created.json()[0]["title"] == payload
    assert client.get("/posts").status_code == 200