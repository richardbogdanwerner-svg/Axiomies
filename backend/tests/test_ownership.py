def test_cross_user_access_returns_404(api):
    app, client, adapter, headers_a = api()
    # second verified user on the same app
    r = client.post(
        "/v1/auth/signup",
        json={"email": "other@example.com", "password": "Password1234", "password_confirmation": "Password1234"},
    )
    assert r.status_code == 201
    token_b = app.state.email_sender.last_for("other@example.com", "verify")
    assert client.post("/v1/auth/verify-email", json={"token": token_b}).status_code == 200
    signin_b = client.post("/v1/auth/signin", json={"email": "other@example.com", "password": "Password1234"})
    headers_b = {"Authorization": f"Bearer {signin_b.json()['access_token']}"}

    note = client.post("/v1/notes", headers=headers_a, json={"title": "Mine", "body": "private text"}).json()
    conv = client.post("/v1/conversations", headers=headers_a, json={}).json()
    study_set = client.post("/v1/study-sets", headers=headers_a, json={"title": "Math"}).json()
    doc = None
    r = client.post(
        "/v1/documents",
        headers=headers_a,
        files={"file": ("notes.txt", b"my private document text", "text/plain")},
    )
    assert r.status_code == 201
    doc = r.json()

    # cross-user reads and writes return 404, not 403
    assert client.patch(f"/v1/notes/{note['id']}", headers=headers_b, json={"title": "x"}).status_code == 404
    assert client.delete(f"/v1/notes/{note['id']}", headers=headers_b).status_code == 404
    assert client.get(f"/v1/study-sets/{study_set['id']}", headers=headers_b).status_code == 404
    assert client.delete(f"/v1/study-sets/{study_set['id']}", headers=headers_b).status_code == 404
    assert client.get(f"/v1/conversations/{conv['id']}", headers=headers_b).status_code == 404
    assert client.post(
        f"/v1/conversations/{conv['id']}/messages", headers=headers_b, json={"content": "hi"}
    ).status_code == 404
    assert client.get(f"/v1/documents/{doc['id']}", headers=headers_b).status_code == 404
    assert client.delete(f"/v1/documents/{doc['id']}", headers=headers_b).status_code == 404
    assert client.post(
        "/v1/context/preview", headers=headers_b, json={"note_ids": [note["id"]]}
    ).status_code == 404
    # A's context preview still works
    assert client.post(
        "/v1/context/preview", headers=headers_a, json={"note_ids": [note["id"]]}
    ).status_code == 200

    # job and export jobs are owned too
    export_job = client.post("/v1/account/export/request", headers=headers_a).json()
    assert client.get(f"/v1/account/export/{export_job['job_id']}", headers=headers_b).status_code == 404
    assert client.get(f"/v1/jobs/{export_job['job_id']}", headers=headers_b).status_code == 404
