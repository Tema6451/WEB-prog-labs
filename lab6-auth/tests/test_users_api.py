from fastapi.testclient import TestClient


def test_post_user_201(client: TestClient):
    response = client.post(
        "/users",
        json={"name": "Artem", "email": "artem@example.com", "age": 20},
    )
    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["id"] > 0
    assert data["email"] == "artem@example.com"


def test_post_user_422_invalid_email(client: TestClient):
    response = client.post(
        "/users",
        json={"name": "Artem", "email": "not-an-email", "age": 20},
    )
    assert response.status_code == 422
    assert "error" in response.json()


def test_post_user_422_age_out_of_range(client: TestClient):
    response = client.post(
        "/users",
        json={"name": "Artem", "email": "a@e.com", "age": 200},
    )
    assert response.status_code == 422


def test_post_user_409_duplicate_email(client: TestClient):
    client.post(
        "/users",
        json={"name": "First", "email": "dup@example.com", "age": 20},
    )
    response = client.post(
        "/users",
        json={"name": "Second", "email": "dup@example.com", "age": 25},
    )
    assert response.status_code == 409
    assert response.json()["error"]["type"] == "conflict"


def test_get_users_200_empty(client: TestClient):
    response = client.get("/users")
    assert response.status_code == 200
    assert response.json() == []


def test_get_users_200_with_data(client: TestClient):
    client.post(
        "/users",
        json={"name": "Test", "email": "a@e.com", "age": 20},
    )
    response = client.get("/users")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_user_200(client: TestClient, existing_user):
    response = client.get(f"/users/{existing_user.id}")
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_get_user_404(client: TestClient):
    response = client.get("/users/999")
    assert response.status_code == 404


def test_put_user_200(client: TestClient, existing_user):
    response = client.put(
        f"/users/{existing_user.id}",
        json={"name": "Updated", "email": "updated@example.com", "age": 30},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated"


def test_put_user_404(client: TestClient):
    response = client.put(
        "/users/999",
        json={"name": "Test", "email": "x@e.com", "age": 20},
    )
    assert response.status_code == 404


def test_put_user_409_other_email(client: TestClient, existing_user):
    new_user_resp = client.post(
        "/users",
        json={"name": "Other", "email": "other@example.com", "age": 30},
    )
    new_user_id = new_user_resp.json()["id"]

    response = client.put(
        f"/users/{new_user_id}",
        json={"name": "Other", "email": existing_user.email, "age": 30},
    )
    assert response.status_code == 409


def test_delete_user_204(client: TestClient, existing_user):
    response = client.delete(f"/users/{existing_user.id}")
    assert response.status_code == 204
    assert response.content == b""

    response = client.get(f"/users/{existing_user.id}")
    assert response.status_code == 404


def test_delete_user_404(client: TestClient):
    response = client.delete("/users/999")
    assert response.status_code == 404