
from app.models import User


def create_user(client, email, full_name="Test User"):
    return client.post(
        "/auth/register",
        json={
            "email": email,
            "full_name": full_name,
            "password": "password123",
        },
    )


def get_token(client, email):
    response = client.post(
        "/auth/login",
        data={
            "username": email,
            "password": "password123",
        },
    )

    return response.json()["access_token"]


def test_get_profile(client):
    create_user(client, "profile@example.com")

    token = get_token(client, "profile@example.com")

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "profile@example.com"
    assert response.json()["role"] == "user"


def test_get_profile_without_token(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_cannot_get_all_users(client):
    create_user(client, "regular@example.com")

    token = get_token(client, "regular@example.com")

    response = client.get(
        "/users/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_admin_can_get_all_users(client, db):
    create_user(client, "admin@example.com")

    admin = db.query(User).filter(
        User.email == "admin@example.com"
    ).first()

    admin.role = "admin"
    db.commit()

    token = get_token(client, "admin@example.com")

    response = client.get(
        "/users/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["role"] == "admin"


def test_admin_can_get_user_by_id(client, db):
    create_user(client, "admin2@example.com")
    create_user(client, "user@example.com")

    admin = db.query(User).filter(
        User.email == "admin2@example.com"
    ).first()

    admin.role = "admin"
    db.commit()

    token = get_token(client, "admin2@example.com")

    user = db.query(User).filter(
        User.email == "user@example.com"
    ).first()

    response = client.get(
        f"/users/{user.id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_user_not_found(client, db):
    create_user(client, "admin3@example.com")

    admin = db.query(User).filter(
        User.email == "admin3@example.com"
    ).first()

    admin.role = "admin"
    db.commit()

    token = get_token(client, "admin3@example.com")

    response = client.get(
        "/users/9999",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
