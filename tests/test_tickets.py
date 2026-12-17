
from app.models import User, Ticket

import pytest

def create_user(client, email, role="user"):
    client.post(
        "/auth/register",
        json={
            "email": email,
            "full_name": "Test User",
            "password": "password123",
        },
    )

    # Назначаем нужную роль в тестовой базе.
    db = client.app.dependency_overrides

    return email


def get_token(client, email):
    response = client.post(
        "/auth/login",
        data={
            "username": email,
            "password": "password123",
        },
    )

    return response.json()["access_token"]


def test_create_ticket(client):
    create_user(client, "ticket_owner@example.com")
    token = get_token(client, "ticket_owner@example.com")

    response = client.post(
        "/tickets/",
        json={
            "title": "Login problem",
            "description": "Cannot log into my account",
            "priority": "high",
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Login problem"
    assert response.json()["status"] == "open"
    assert response.json()["priority"] == "high"


def test_get_own_tickets(client):
    create_user(client, "owner@example.com")
    token = get_token(client, "owner@example.com")

    client.post(
        "/tickets/",
        json={
            "title": "My ticket",
            "description": "Description of my ticket",
            "priority": "medium",
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(
        "/tickets/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "My ticket"


def test_user_cannot_access_another_users_ticket(client, db):
    create_user(client, "owner2@example.com")
    create_user(client, "other@example.com")

    owner_token = get_token(client, "owner2@example.com")
    other_token = get_token(client, "other@example.com")

    ticket_response = client.post(
        "/tickets/",
        json={
            "title": "Private ticket",
            "description": "This ticket belongs to another user",
            "priority": "low",
        },
        headers={"Authorization": f"Bearer {owner_token}"},
    )

    ticket_id = ticket_response.json()["id"]

    response = client.get(
        f"/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )

    assert response.status_code == 403


def test_support_can_update_ticket(client, db):
    client.post(
        "/auth/register",
        json={
            "email": "support@example.com",
            "full_name": "Support User",
            "password": "password123",
        },
    )

    support = db.query(User).filter(
        User.email == "support@example.com"
    ).first()
    support.role = "support"
    db.commit()

    token = get_token(client, "support@example.com")

    ticket = Ticket(
        title="Test ticket",
        description="Ticket for update testing",
        owner_id=support.id,
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    response = client.patch(
        f"/tickets/{ticket.id}",
        json={"status": "in_progress"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


def test_user_cannot_update_ticket(client, db):
    client.post(
        "/auth/register",
        json={
            "email": "regular2@example.com",
            "full_name": "Regular User",
            "password": "password123",
        },
    )

    user = db.query(User).filter(
        User.email == "regular2@example.com"
    ).first()

    token = get_token(client, "regular2@example.com")

    ticket = Ticket(
        title="Test ticket",
        description="Ticket for permission testing",
        owner_id=user.id,
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    response = client.patch(
        f"/tickets/{ticket.id}",
        json={"status": "resolved"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_admin_can_delete_ticket(client, db):
    client.post(
        "/auth/register",
        json={
            "email": "admin_ticket@example.com",
            "full_name": "Admin User",
            "password": "password123",
        },
    )

    admin = db.query(User).filter(
        User.email == "admin_ticket@example.com"
    ).first()
    admin.role = "admin"
    db.commit()

    token = get_token(client, "admin_ticket@example.com")

    ticket = Ticket(
        title="Ticket to delete",
        description="This ticket will be deleted",
        owner_id=admin.id,
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    response = client.delete(
        f"/tickets/{ticket.id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 204



@pytest.mark.parametrize(
    "field",
    ["status", "priority"],
)
def test_ticket_update_rejects_null_values(client, db, field):
    client.post(
        "/auth/register",
        json={
            "email": "support_null@example.com",
            "full_name": "Support User",
            "password": "password123",
        },
    )

    support = db.query(User).filter(
        User.email == "support_null@example.com"
    ).first()

    support.role = "support"
    db.commit()

    token = get_token(client, "support_null@example.com")

    ticket = Ticket(
        title="Validation test",
        description="Testing null values",
        owner_id=support.id,
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    response = client.patch(
        f"/tickets/{ticket.id}",
        json={field: None},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422
