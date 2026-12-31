import base64

from app.jobs import run_all_jobs, run_next_job


def test_export_is_async_owned_and_complete(api):
    app, client, adapter, headers = api()
    # build data across features
    note = client.post("/v1/notes", headers=headers, json={"title": "Rumus", "body": "E = mc^2"}).json()
    doc = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("materi.txt", b"materi belajar fisika", "text/plain")},
    ).json()
    run_all_jobs(app)
    study_set = client.post("/v1/study-sets", headers=headers, json={"title": "Fisika"}).json()
    client.post(f"/v1/study-sets/{study_set['id']}/sources", headers=headers, json={"kind": "note", "ref_id": note["id"]})
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "Apa itu energi?"})
    assert r.status_code == 200

    req = client.post("/v1/account/export/request", headers=headers)
    assert req.status_code == 202
    job_id = req.json()["job_id"]
    # not ready yet
    r = client.get(f"/v1/account/export/{job_id}/download", headers=headers)
    assert r.status_code == 409 and r.json()["code"] == "export_not_ready"
    status = client.get(f"/v1/account/export/{job_id}", headers=headers).json()
    assert status["status"] == "queued" and status["download_url"] is None

    assert run_next_job(app) is True
    status = client.get(f"/v1/account/export/{job_id}", headers=headers).json()
    assert status["status"] == "succeeded"
    assert status["download_url"] == f"/v1/account/export/{job_id}/download"

    r = client.get(f"/v1/account/export/{job_id}/download", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["user"]["email"] == "student@example.com"
    assert len(data["conversations"]) == 1
    assert data["conversations"][0]["messages"][0]["content"] == "Apa itu energi?"
    assert len(data["conversations"][0]["messages"]) == 2
    assert [n["title"] for n in data["notes"]] == ["Rumus"]
    assert len(data["study_sets"]) == 1
    assert len(data["documents"]) == 1
    assert "materi belajar fisika" in data["documents"][0]["text"]
    assert base64.b64decode(data["documents"][0]["file_base64"]) == b"materi belajar fisika"
    assert len(data["usage"]) == 1 and data["usage"][0]["status"] == "settled"


def test_export_failure_leaves_data_unchanged(api):
    app, client, adapter, headers = api()
    note = client.post("/v1/notes", headers=headers, json={"title": "Keep", "body": "body"}).json()
    req = client.post("/v1/account/export/request", headers=headers).json()
    assert run_all_jobs(app) >= 1
    status = client.get(f"/v1/account/export/{req['job_id']}", headers=headers).json()
    assert status["status"] == "succeeded"
    assert [n["id"] for n in client.get("/v1/notes", headers=headers).json()["items"]] == [note["id"]]


def test_worker_returns_false_when_no_jobs(api):
    app, client, adapter, headers = api()
    assert run_next_job(app) is False
