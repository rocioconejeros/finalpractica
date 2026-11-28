import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from database import get_session
from main import app


@pytest.fixture()
def engine():
    # Base de datos en memoria: cada test empieza de cero y no toca clase4.db
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture()
def client(engine):
    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    yield TestClient(app)  # sin `with`: no ejecuta el lifespan (que usaría la BD real)
    app.dependency_overrides.clear()


@pytest.fixture()
def sql_log(engine):
    """Lista con cada sentencia SQL que se ejecuta: sirve para contar consultas."""
    statements: list[str] = []

    def record(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    yield statements
    event.remove(engine, "before_cursor_execute", record)


def register_and_login(client, username: str) -> dict:
    body = {"username": username, "password": "supersecreta123"}
    assert client.post("/auth/register", json=body).status_code == 201
    r = client.post("/auth/login", data=body)  # el login usa formulario, no JSON
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def user_id(client, headers) -> int:
    return client.get("/auth/me", headers=headers).json()["id"]


def new_post(client, headers, title="Hola") -> int:
    r = client.post("/posts", json={"title": title, "content": "contenido"}, headers=headers)
    assert r.status_code == 201
    return r.json()["id"]


# ── Regresión: clases 2 y 3 siguen funcionando ─────────────────────────────────
def test_previous_classes_still_work(client):
    alice, bob = register_and_login(client, "alice"), register_and_login(client, "bob")
    post_id = new_post(client, alice)

    assert client.post("/posts", json={"title": "x", "content": "y"}).status_code == 401
    assert client.delete(f"/posts/{post_id}", headers=bob).status_code == 403
    assert client.put(f"/posts/{post_id}/like", headers=bob).json()["likes_count"] == 1


# ── Follows ────────────────────────────────────────────────────────────────────
def test_follow_updates_both_counters_and_is_idempotent(client):
    alice, bob = register_and_login(client, "alice"), register_and_login(client, "bob")
    alice_id, bob_id = user_id(client, alice), user_id(client, bob)

    r = client.put(f"/users/{bob_id}/follow", headers=alice)  # alice sigue a bob
    assert r.status_code == 200
    assert (r.json()["followers_count"], r.json()["following_count"]) == (1, 0)  # bob

    assert client.put(f"/users/{bob_id}/follow", headers=alice).json()["followers_count"] == 1

    alice_profile = client.get(f"/users/{alice_id}").json()
    assert (alice_profile["followers_count"], alice_profile["following_count"]) == (0, 1)


def test_cannot_follow_yourself(client, engine):
    from models import Follow

    alice = register_and_login(client, "alice")
    alice_id = user_id(client, alice)

    assert client.put(f"/users/{alice_id}/follow", headers=alice).status_code == 400

    # ...y aunque alguien se saltee la API, la base de datos también lo rechaza
    with