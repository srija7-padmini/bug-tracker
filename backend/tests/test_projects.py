from tests.conftest import auth_headers, signup


def create_project(client, token, name="Demo Project", key="DEMO"):
    return client.post(
        "/api/projects",
        json={"name": name, "key": key, "description": "A demo project"},
        headers=auth_headers(token),
    )


def test_create_project_makes_creator_maintainer(client):
    token = signup(client).json()["access_token"]
    response = create_project(client, token)

    assert response.status_code == 201
    body = response.json()
    assert body["key"] == "DEMO"
    assert body["role"] == "maintainer"


def test_create_project_duplicate_key_conflict(client):
    token = signup(client).json()["access_token"]
    create_project(client, token)
    response = create_project(client, token, name="Other")

    assert response.status_code == 409


def test_list_projects_returns_only_member_projects(client):
    token_a = signup(client, name="Alice", email="alice@example.com").json()["access_token"]
    token_b = signup(client, name="Bob", email="bob@example.com").json()["access_token"]

    create_project(client, token_a)

    response_a = client.get("/api/projects", headers=auth_headers(token_a))
    response_b = client.get("/api/projects", headers=auth_headers(token_b))

    assert len(response_a.json()) == 1
    assert len(response_b.json()) == 0


def test_maintainer_can_add_member(client):
    token_a = signup(client, name="Alice", email="alice@example.com").json()["access_token"]
    signup(client, name="Bob", email="bob@example.com")

    project_id = create_project(client, token_a).json()["id"]
    response = client.post(
        f"/api/projects/{project_id}/members",
        json={"email": "bob@example.com", "role": "member"},
        headers=auth_headers(token_a),
    )

    assert response.status_code == 201
    assert response.json()["email"] == "bob@example.com"


def test_non_member_cannot_add_member(client):
    token_a = signup(client, name="Alice", email="alice@example.com").json()["access_token"]
    token_b = signup(client, name="Bob", email="bob@example.com").json()["access_token"]

    project_id = create_project(client, token_a).json()["id"]
    response = client.post(
        f"/api/projects/{project_id}/members",
        json={"email": "alice@example.com", "role": "member"},
        headers=auth_headers(token_b),
    )

    assert response.status_code == 403


def test_member_role_cannot_add_member(client):
    token_a = signup(client, name="Alice", email="alice@example.com").json()["access_token"]
    token_b = signup(client, name="Bob", email="bob@example.com").json()["access_token"]
    token_c = signup(client, name="Carol", email="carol@example.com").json()["access_token"]

    project_id = create_project(client, token_a).json()["id"]
    client.post(
        f"/api/projects/{project_id}/members",
        json={"email": "bob@example.com", "role": "member"},
        headers=auth_headers(token_a),
    )

    response = client.post(
        f"/api/projects/{project_id}/members",
        json={"email": "carol@example.com", "role": "member"},
        headers=auth_headers(token_b),
    )

    assert response.status_code == 403
