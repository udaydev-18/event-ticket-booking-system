from test_auth import client
from test_events import get_headers, create_event


def setup_event(client):
    admin = get_headers(client, admin=True)

    event = create_event(
        client, admin, available_seats=10
    ).json()

    client.post("/api/auth/register", json={
        "name": "Customer",
        "email": "customer@example.com",
        "password": "Password123"
    })

    token = client.post("/api/auth/login", json={
        "email": "customer@example.com",
        "password": "Password123"
    }).json()["access_token"]

    user = {"Authorization": f"Bearer {token}"}

    return admin, user, event["id"]


def book(client, headers, event_id, tickets=2):
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=headers
    )


def cancel(client, headers, booking_id):
    return client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers
    )


def seats(client, headers, event_id):
    events = client.get(
        "/api/events", headers=headers
    ).json()

    return next(
        e["available_seats"]
        for e in events if e["id"] == event_id
    )


def test_successful_booking(client):
    admin, user, event_id = setup_event(client)

    response = book(client, user, event_id)

    assert response.status_code == 201
    assert response.json()["tickets"] == 2
    assert response.json()["total_price"] == 100000
    assert response.json()["status"] == "CONFIRMED"
    assert seats(client, user, event_id) == 8


def test_overbooking(client):
    admin, user, event_id = setup_event(client)

    assert book(
        client, user, event_id, 11
    ).status_code == 400

    assert seats(client, user, event_id) == 10


def test_zero_tickets(client):
    admin, user, event_id = setup_event(client)

    assert book(
        client, user, event_id, 0
    ).status_code == 422


def test_negative_tickets(client):
    admin, user, event_id = setup_event(client)

    assert book(
        client, user, event_id, -2
    ).status_code == 422


def test_fractional_tickets(client):
    admin, user, event_id = setup_event(client)

    assert book(
        client, user, event_id, 2.5
    ).status_code == 422


def test_booking_missing_event(client):
    admin, user, event_id = setup_event(client)

    assert book(
        client, user, 99999
    ).status_code == 404


def test_my_bookings(client):
    admin, user, event_id = setup_event(client)

    book(client, user, event_id)

    response = client.get(
        "/api/bookings/me", headers=user
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert client.get(
        "/api/bookings/me", headers=admin
    ).json() == []


def test_cancel_booking(client):
    admin, user, event_id = setup_event(client)

    booking_id = book(
        client, user, event_id
    ).json()["id"]

    response = cancel(client, user, booking_id)

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    assert seats(client, user, event_id) == 10


def test_double_cancellation(client):
    admin, user, event_id = setup_event(client)

    booking_id = book(
        client, user, event_id
    ).json()["id"]

    cancel(client, user, booking_id)

    assert cancel(
        client, user, booking_id
    ).status_code == 400

    assert seats(client, user, event_id) == 10


def test_other_user_cannot_cancel(client):
    admin, user, event_id = setup_event(client)

    booking_id = book(
        client, user, event_id
    ).json()["id"]

    assert cancel(
        client, admin, booking_id
    ).status_code == 403


def test_admin_add_seats(client):
    admin, user, event_id = setup_event(client)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 5},
        headers=admin
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 15


def test_user_cannot_add_seats(client):
    admin, user, event_id = setup_event(client)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 5},
        headers=user
    )

    assert response.status_code == 403


def test_invalid_add_seats(client):
    admin, user, event_id = setup_event(client)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": -5},
        headers=admin
    )

    assert response.status_code == 422


def test_booking_price_preserved(client):
    admin, user, event_id = setup_event(client)

    book(client, user, event_id)

    client.put(
        f"/api/events/{event_id}",
        json={"ticket_price": 90000},
        headers=admin
    )

    response = client.get(
        "/api/bookings/me", headers=user
    )

    assert response.json()[0]["total_price"] == 100000


def test_sold_out_event(client):
    admin, user, event_id = setup_event(client)

    assert book(
        client, user, event_id, 10
    ).status_code == 201

    assert book(
        client, user, event_id, 1
    ).status_code == 400


def test_unauthenticated_booking(client):
    response = client.post(
        "/api/events/1/book",
        json={"tickets": 2}
    )

    assert response.status_code == 401


def test_past_event_booking(client):
    from datetime import datetime, timedelta, timezone
    from app.main import app
    from app.database import get_db
    from app.models import Event

    admin, user, event_id = setup_event(client)

    generator = app.dependency_overrides[get_db]()
    db = next(generator)

    try:
        event = db.get(Event, event_id)
        event.event_date_time = (
            datetime.now(timezone.utc) - timedelta(days=1)
        ).replace(tzinfo=None)
        db.commit()
    finally:
        generator.close()

    assert book(
        client, user, event_id
    ).status_code == 400


def test_cancel_after_event_start(client):
    from datetime import datetime, timedelta, timezone
    from app.main import app
    from app.database import get_db
    from app.models import Event

    admin, user, event_id = setup_event(client)

    booking_id = book(
        client, user, event_id
    ).json()["id"]

    generator = app.dependency_overrides[get_db]()
    db = next(generator)

    try:
        event = db.get(Event, event_id)
        event.event_date_time = (
            datetime.now(timezone.utc) - timedelta(days=1)
        ).replace(tzinfo=None)
        db.commit()
    finally:
        generator.close()

    assert cancel(
        client, user, booking_id
    ).status_code == 400
