from fastapi.testclient import TestClient


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_put_other_user_403(client: TestClient, user_token: str, existing_user):
    response = client.put(
        f"/users/{existing_user.id}",
        json={"name": "Hacker", "email": "h@e.com", "age": 20},
        headers=auth(user_token),
    )
    assert response.status_code == 403


def test_delete_other_user_403(client: TestClient, user_token: str, existing_user):
    response = client.delete(f"/users/{existing_user.id}", headers=auth(user_token))
    assert response.status_code == 403


def test_admin_users_401_without_token(client: TestClient):
    assert client.get("/admin/users").status_code == 401


def test_admin_users_403_for_regular_user(client: TestClient, user_token: str):
    assert client.get("/admin/users", headers=auth(user_token)).status_code == 403


def test_admin_users_200_for_admin(client: TestClient, admin_token: str):
    assert client.get("/admin/users", headers=auth(admin_token)).status_code == 200


def test_delete_own_post_204(client: TestClient, user_token: str):
    me = client.get("/auth/me", headers=auth(user_token)).json()
    created = client.post(
        "/posts/bulk", json={"user_id": me["id"], "posts": [{"title": "Mine", "body": "b"}]}
    ).json()
    response = client.delete(f"/posts/{created[0]['id']}", headers=auth(user_token))
    assert response.status_code == 204


def test_delete_other_post_403(client: TestClient, user_token: str, existing_user):
    created = client.post(
        "/posts/bulk",
        json={"user_id": existing_user.id, "posts": [{"title": "NotMine", "body": "b"}]},
    ).json()
    response = client.delete(f"/posts/{created[0]['id']}", headers=auth(user_token))
    assert response.status_code == 403