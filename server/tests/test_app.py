import os
import sys

os.environ["DATABASE_URI"] = "sqlite:///:memory:"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

from app import app  # noqa: E402
from config import db  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def signup(client, username="tester", password="secret123"):
    return client.post("/signup", json={
        "username": username, "password": password, "password_confirmation": password,
    })


def test_signup_login_check_logout(client):
    assert signup(client).status_code == 201
    assert signup(client).status_code == 422  # duplicate username
    assert client.get("/check_session").status_code == 200
    assert client.delete("/logout").status_code == 204
    assert client.get("/check_session").status_code == 401
    assert client.post("/login", json={"username": "tester", "password": "nope"}).status_code == 401
    res = client.post("/login", json={"username": "tester", "password": "secret123"})
    assert res.status_code == 200 and "password" not in str(res.json)


def test_notes_require_login(client):
    assert client.get("/notes").status_code == 401
    assert client.post("/notes", json={"title": "x", "content": "y"}).status_code == 401


def test_crud_and_pagination(client):
    signup(client)
    assert client.post("/notes", json={"title": ""}).status_code == 422
    for i in range(12):
        assert client.post("/notes", json={"title": f"n{i}", "content": "c"}).status_code == 201

    page = client.get("/notes?page=2&per_page=5").json
    assert page["total"] == 12 and page["pages"] == 3 and len(page["notes"]) == 5

    note_id = page["notes"][0]["id"]
    res = client.patch(f"/notes/{note_id}", json={"title": "updated"})
    assert res.status_code == 200 and res.json["title"] == "updated"
    assert client.delete(f"/notes/{note_id}").status_code == 204
    assert client.get(f"/notes/{note_id}").status_code == 404


def test_users_cannot_touch_each_others_notes(client):
    signup(client, "owner")
    note_id = client.post("/notes", json={"title": "secret", "content": "mine"}).json["id"]
    client.delete("/logout")

    signup(client, "intruder")
    assert client.get("/notes").json["total"] == 0
    assert client.get(f"/notes/{note_id}").status_code == 403
    assert client.patch(f"/notes/{note_id}", json={"title": "hacked"}).status_code == 403
    assert client.delete(f"/notes/{note_id}").status_code == 403
