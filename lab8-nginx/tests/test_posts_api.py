import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from app.models import User
from tests.conftest import engine


def make_user(client: TestClient, n: int | None = None) -> int:
    suffix = "" if n is None else str(n)
    resp = client.post(
        "/users",
        json={"name": f"Author{suffix}", "email": f"author{suffix}@example.com", "age": 30},
    )
    return resp.json()["id"]


def test_bulk_201(client: TestClient):
    uid = make_user(client)
    resp = client.post(
        "/posts/bulk",
        json={"user_id": uid, "posts": [{"title": "A", "body": "a"}, {"title": "B", "body": "b"}]},
    )
    assert resp.status_code == 201
    assert len(resp.json()) == 2


def test_bulk_409_atomic_rollback(client: TestClient):
    uid = make_user(client)
    resp = client.post(
        "/posts/bulk",
        json={"user_id": uid, "posts": [{"title": "Same", "body": "a"}, {"title": "Same", "body": "b"}]},
    )
    assert resp.status_code == 409
    listing = client.get("/posts")
    assert listing.json() == []


def test_bulk_404_user(client: TestClient):
    resp = client.post(
        "/posts/bulk", json={"user_id": 999, "posts": [{"title": "A", "body": "a"}]}
    )
    assert resp.status_code == 404


def test_list_with_author(client: TestClient):
    uid = make_user(client)
    client.post("/posts/bulk", json={"user_id": uid, "posts": [{"title": "A", "body": "a"}]})
    resp = client.get("/posts")
    assert resp.status_code == 200
    assert resp.json()[0]["author_name"] == "Author"


def test_n_plus_one_query_count(client: TestClient):
    for i in range(5):
        uid = make_user(client, i)
        client.post(
            "/posts/bulk",
            json={"user_id": uid, "posts": [{"title": f"T{i}", "body": "b"}]},
        )

    counts = {"naive": 0, "optimized": 0}
    target = {"mode": None}

    def counter(conn, cursor, statement, parameters, context, executemany):
        if statement.strip().upper().startswith("SELECT") and target["mode"]:
            counts[target["mode"]] += 1

    event.listen(engine, "after_cursor_execute", counter)
    try:
        target["mode"] = "naive"
        client.get("/posts/naive")
        target["mode"] = "optimized"
        client.get("/posts")
    finally:
        event.remove(engine, "after_cursor_execute", counter)

    assert counts["naive"] > counts["optimized"]
    assert counts["optimized"] <= 3


def test_optimistic_lock_conflict():
    with Session(engine) as s:
        u = User(name="Lock", email="lock@example.com", age=20)
        s.add(u)
        s.commit()
        uid = u.id
    s1 = Session(engine)
    s2 = Session(engine)
    try:
        a = s1.get(User, uid)
        b = s2.get(User, uid)
        a.name = "First"
        s1.commit()
        b.name = "Second"
        with pytest.raises(StaleDataError):
            s2.commit()
    finally:
        s1.close()
        s2.close()
        with Session(engine) as s:
            obj = s.get(User, uid)
            if obj:
                s.delete(obj)
                s.commit()