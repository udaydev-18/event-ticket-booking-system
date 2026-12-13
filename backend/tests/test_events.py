from datetime import datetime, timedelta, timezone

from test_auth import client, register, login
from app.models import User
from app.database import get_db


def get_headers(client, admin=False):
    register(client)

    if admin:
        from app.main import app

        session_generator = app.dependency_overrides[get_db]()
        db = next(session_generator)

        try:
            user = db.query(User).filter_by(
                email="test@example.com"
            ).first()
            user.role = "ADMIN"
            db.commit()
        finally:
            session_generator.close()

    token = login(client).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def event_data(**changes):
    data = {
        "event_code": "EVT001",
        "name": "Music Concert",
        "venue": "Kurnool",
        "category": "Music",
        "event_date_time": (
            datetime.now(timezone.utc) + timedelta(days=10)
        ).isoformat(),
        "ticket_price": 50000,
        "available_seats": 100
    }

    data.update(changes)
    return data


def create_event(client, headers, **changes):
    return client.post(
        "/api/events",
        json=event_data(**changes),
        headers=headers
    )


def test_create_event(client):
    headers = get_headers(client, admin=True)
    response = create_event(client, headers)

    assert response.status_code == 201
    assert response.json()["event_code"] == "EVT001"


def test_user_cannot_create_event(client):
    headers = get_headers(client)
    assert create_event(client, headers).status_code == 403


def test_duplicate_event_code(client):
    headers = get_headers(client, admin=True)
    create_event(client, headers)

    assert create_event(client, headers).status_code == 409


def test_list_events(client):
    headers = get_headers(client, admin=True)
    create_event(client, headers)

    response = client.get("/api/events", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_unauthenticated_events(client):
    assert client.get("/api/events").status_code == 401


def test_update_event(client):
    headers = get_headers(client, admin=True)
    event_id = create_event(client, headers).json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json={"name": "Updated Concert"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Concert"


def test_delete_event(client):
    headers = get_headers(client, admin=True)
    event_id = create_event(client, headers).json()["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=headers
    )

    assert response.status_code == 204
    assert client.get(
        "/api/events", headers=headers
    ).json() == []


def test_search_by_name(client):
    headers = get_headers(client, admin=True)
    create_event(client, headers)

    response = client.get(
        "/api/events/search?name=concert",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_by_category(client):
    headers = get_headers(client, admin=True)
    create_event(client, headers)

    response = client.get(
        "/api/events/search?category=Sports",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_search_by_price(client):
    headers = get_headers(client, admin=True)
    create_event(client, headers)

    response = client.get(
        "/api/events/search?min_price=10000&max_price=60000",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_negative_price(client):
    headers = get_headers(client, admin=True)

    assert create_event(
        client, headers, ticket_price=-100
    ).status_code == 422


def test_past_event(client):
    headers = get_headers(client, admin=True)

    past = (
        datetime.now(timezone.utc) - timedelta(days=1)
    ).isoformat()

    assert create_event(
        client, headers, event_date_time=past
    ).status_code == 422


def test_event_not_found(client):
    headers = get_headers(client, admin=True)

    response = client.put(
        "/api/events/99999",
        json={"name": "New Event"},
        headers=headers
    )

    assert response.status_code == 404


def test_duplicate_code_on_update(client):
    headers = get_headers(client, admin=True)

    create_event(client, headers)

    event_id = create_event(
        client, headers, event_code="EVT002"
    ).json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json={"event_code": "EVT001"},
        headers=headers
    )

    assert response.status_code == 409


def test_user_cannot_update_or_delete(client):
    headers = get_headers(client, admin=True)
    event_id = create_event(client, headers).json()["id"]

    from app.main import app

    generator = app.dependency_overrides[get_db]()
    db = next(generator)

    try:
        user = db.query(User).first()
        user.role = "USER"
        db.commit()
    finally:
        generator.close()

    assert client.put(
        f"/api/events/{event_id}",
        json={"name": "Changed"},
        headers=headers
    ).status_code == 403

    assert client.delete(
        f"/api/events/{event_id}",
        headers=headers
    ).status_code == 403
