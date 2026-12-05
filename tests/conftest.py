import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.models
from app.database import Base, get_db
from app.main import app

test_engine = create_engine(os.environ["TEST_DATABASE_URL"])
if test_engine.url.database != "notes_test":
    raise RuntimeError("Unsafe test database!")

TestingSession = sessionmaker(bind=test_engine)


def override_get_db():
    with TestingSession() as session:
        yield session


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def auth_headers(client):
    token = client.post("/users", json={"username": "tester"}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def existing_note(client, auth_headers):
    payload = {"title": "Покупки", "content": "Молоко и хлеб", "tag": "home"}
    return client.post("/notes", json=payload, headers=auth_headers).json()


@pytest.fixture
def foreign_note(client):
    token = client.post("/users", json={"username": "other"}).json()["token"]
    payload = {"title": "Чужая заметка", "content": "Секрет"}
    headers = {"Authorization": f"Bearer {token}"}
    return client.post("/notes", json=payload, headers=headers).json()
