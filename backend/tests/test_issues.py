from tests.conftest import auth_headers, signup


def setup_project_with_member(client):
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

    return project["id"], token_maintainer, token_member


def test_member_can_create_issue(client):
    project_id, _, token_member = setup_project_with_member(client)

    response = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug 1", "description": "Something broke", "priority": "high"},
        headers=auth_headers(token_member),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Bug 1"
    assert body["status"] == "open"
    assert body["reporter"]["email"] == "bob@example.com"


def test_non_member_cannot_create_issue(client):
    project_id, _, _ = setup_project_with_member(client)
    outsider_token = signup(client, name="Carol", email="carol@example.com").json()["access_token"]

    response = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug 1"},
        headers=auth_headers(outsider_token),
    )

    assert response.status_code == 403


def test_list_issues_filters_by_status(client):
    project_id, maintainer_token, member_token = setup_project_with_member(client)

    issue = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug 1"},
        headers=auth_headers(member_token),
    ).json()

    client.patch(
        f"/api/issues/{issue['id']}",
        json={"status": "closed"},
        headers=auth_headers(maintainer_token),
    )

    client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug 2"},
        headers=auth_headers(member_token),
    )

    response = client.get(
        f"/api/projects/{project_id}/issues?status=closed", headers=auth_headers(member_token)
    )

    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["title"] == "Bug 1"


def test_reporter_can_update_own_issue_title(client):
    project_id, _, member_token = setup_project_with_member(client)

    issue = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Original title"},
        headers=auth_headers(member_token),
    ).json()

    response = client.patch(
        f"/api/issues/{issue['id']}",
        json={"title": "Updated title"},
        headers=auth_headers(member_token),
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"


def test_reporter_cannot_change_status_of_own_issue(client):
    project_id, _, member_token = setup_project_with_member(client)

    issue = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug"},
        headers=auth_headers(member_token),
    ).json()

    response = client.patch(
        f"/api/issues/{issue['id']}",
        json={"status": "closed"},
        headers=auth_headers(member_token),
    )

    assert response.status_code == 403


def test_maintainer_can_assign_and_close_any_issue(client):
    project_id, maintainer_token, member_token = setup_project_with_member(client)

    issue = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug"},
        headers=auth_headers(member_token),
    ).json()

    response = client.patch(
        f"/api/issues/{issue['id']}",
        json={"status": "closed", "assignee_id": None},
        headers=auth_headers(maintainer_token),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "closed"


def test_non_reporter_non_maintainer_cannot_update_issue(client):
    project_id, maintainer_token, member_token = setup_project_with_member(client)

    issue = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug"},
        headers=auth_headers(maintainer_token),
    ).json()

    response = client.patch(
        f"/api/issues/{issue['id']}",
        json={"title": "Hijacked"},
        headers=auth_headers(member_token),
    )

    assert response.status_code == 403


def test_only_maintainer_can_delete_issue(client):
    project_id, maintainer_token, member_token = setup_project_with_member(client)

    issue = client.post(
        f"/api/projects/{project_id}/issues",
        json={"title": "Bug"},
        headers=auth_headers(member_token),
    ).json()

    denied = client.delete(f"/api/issues/{issue['id']}", headers=auth_headers(member_token))
    assert denied.status_code == 403

    allowed = client.delete(f"/api/issues/{issue['id']}", headers=auth_headers(maintainer_token))
    assert allowed.status_code == 204

    missing = client.get(f"/api/issues/{issue['id']}", headers=auth_headers(maintainer_token))
    assert missing.status_code == 404
