from tests.conftest import auth_headers, signup


def test_signup_creates_user_and_returns_token(client):
    response = signup(client)

    assert response.status_code == 201
    body = response.json()
    assert body["access_token"]
    assert body["user"]["email"] == "alice@example.com"
    assert "password" not in body["user"]


def test_signup_duplicate_email_returns_conflict(client):
    signup(client)
    response = signup(client, name="Alice Two")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


def test_login_with_correct_credentials(client):
    signup(client)
    response = client.post("/api/auth/login", json={"email": "alice@example.com", "password": "password123"})

    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_with_wrong_password_returns_unauthorized(client):
    signup(client)
    response = client.post("/api/auth/login", json={"email": "alice@example.com", "password": "wrong-password"})

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_get_me_requires_auth(client):
    response = client.get("/api/me")
    assert response.status_code == 401


def test_get_me_returns_current_user(client):
    token = signup(client).json()["access_token"]
    response = client.get("/api/me", headers=auth_headers(token))

    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"
