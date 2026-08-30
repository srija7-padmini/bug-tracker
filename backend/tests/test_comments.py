from tests.conftest import auth_headers, signup


def setup_issue(client):
    token_maintainer = signup(client, name="Alice", email="alice@example.com").json()["access_token"]
    token_member = signup(client, name="Bob", email="bob@example.com").json()["access_token"]

    project = client.post(
        "/api/projects",
        json={"name": "Demo", "key": "DEMO", "description": "demo"},
        headers=auth_headers(token_maintainer),
    ).json()

    client.post(
        f"/api/projects/{project['id']}/members",
        json={"email": "bob@example.com", "role": "member"},
        headers=auth_headers(token_maintainer),
    )

    issue = client.post(
        f"/api/projects/{project['id']}/issues",
        json={"title": "Bug"},
        headers=auth_headers(token_member),
    ).json()

    return issue["id"], token_maintainer, token_member


def test_member_can_add_comment(client):
    issue_id, _, token_member = setup_issue(client)

    response = client.post(
        f"/api/issues/{issue_id}/comments",
        json={"body": "Looking into this"},
        headers=auth_headers(token_member),
    )

    assert response.status_code == 201
    assert response.json()["body"] == "Looking into this"


def test_list_comments_returns_in_order(client):
    issue_id, maintainer_token, member_token = setup_issue(client)

    client.post(
        f"/api/issues/{issue_id}/comments", json={"body": "First"}, headers=auth_headers(member_token)
    )
    client.post(
        f"/api/issues/{issue_id}/comments", json={"body": "Second"}, headers=auth_headers(maintainer_token)
    )

    response = client.get(f"/api/issues/{issue_id}/comments", headers=auth_headers(member_token))

    assert response.status_code == 200
    bodies = [c["body"] for c in response.json()]
    assert bodies == ["First", "Second"]


def test_non_member_cannot_comment(client):
    issue_id, _, _ = setup_issue(client)
    outsider_token = signup(client, name="Carol", email="carol@example.com").json()["access_token"]

    response = client.post(
        f"/api/issues/{issue_id}/comments",
        json={"body": "Sneaky comment"},
        headers=auth_headers(outsider_token),
    )

    assert response.status_code == 403
