import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine

from app.database import get_db
from app.models import Base


@pytest.fixture
def client():
    from app.main import app

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def register(client):
    return client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "Password123"
    })


def login(client):
    return client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "Password123"
    })


def test_register(client):
    response = register(client)
    assert response.status_code == 201
    assert response.json()["role"] == "USER"
    assert "password_hash" not in response.json()


def test_duplicate_email(client):
    register(client)
    assert register(client).status_code == 409


def test_invalid_email(client):
    response = client.post("/api/auth/register", json={
        "name": "Test",
        "email": "invalid",
        "password": "Password123"
    })
    assert response.status_code == 422


def test_short_password(client):
    response = client.post("/api/auth/register", json={
        "name": "Test",
        "email": "test@example.com",
        "password": "123"
    })
    assert response.status_code == 422


def test_login(client):
    register(client)
    response = login(client)
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_wrong_password(client):
    register(client)
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_protected_endpoint(client):
    assert client.get("/api/auth/me").status_code == 401


def test_authenticated_user(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.get("/api/auth/me", headers={
        "Authorization": f"Bearer {token}"
    })

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_invalid_token(client):
    response = client.get("/api/auth/me", headers={
        "Authorization": "Bearer invalid-token"
    })
    assert response.status_code == 401


def test_registration_cannot_create_admin(client):
    response = client.post("/api/auth/register", json={
        "name": "Test",
        "email": "admin@example.com",
        "password": "Password123",
        "role": "ADMIN"
    })

    assert response.status_code == 201
    assert response.json()["role"] == "USER"
