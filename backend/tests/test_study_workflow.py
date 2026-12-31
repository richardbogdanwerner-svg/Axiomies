from datetime import datetime, timedelta, timezone

from app.jobs import run_all_jobs


def iso(dt: datetime) -> str:
    return dt.isoformat()


def test_full_study_workflow(api):
    app, client, adapter, headers = api()
    now = datetime.now(timezone.utc)
    exam = now + timedelta(days=10)

    # upload + process a document
    doc = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("bio.txt", b"Mitokondria menghasilkan energi untuk sel.", "text/plain")},
    ).json()
    run_all_jobs(app)
    assert client.get(f"/v1/documents/{doc['id']}", headers=headers).json()["status"] == "ready"

    # exam date must be in the future
    past = client.post(
        "/v1/study-sets",
        headers=headers,
        json={"title": "Old", "exam_at": iso(now - timedelta(days=1))},
    )
    assert past.status_code == 422 and past.json()["code"] == "exam_date_not_future"

    study_set = client.post(
        "/v1/study-sets",
        headers=headers,
        json={"title": "Biologi", "subject": "IPA", "exam_at": iso(exam)},
    )
    assert study_set.status_code == 201
    set_id = study_set.json()["id"]
    # 0 of 0 sessions is an empty state, not 100%
    assert study_set.json()["progress"] == {"completed": 0, "total": 0, "ratio": None}

    # brief without sources is explained, not faked
    r = client.post(f"/v1/study-sets/{set_id}/brief/generate", headers=headers, json={})
    assert r.status_code == 422 and r.json()["code"] == "not_enough_source_text"

    r = client.post(
        f"/v1/study-sets/{set_id}/sources",
        headers=headers,
        json={"kind": "document", "ref_id": doc["id"]},
    )
    assert r.status_code == 201
    r = client.post(
        f"/v1/study-sets/{set_id}/sources",
        headers=headers,
        json={"kind": "document", "ref_id": doc["id"]},
    )
    assert r.status_code == 409 and r.json()["code"] == "duplicate_source"

    # brief generation is a background job with job status polling
    r = client.post(f"/v1/study-sets/{set_id}/brief/generate", headers=headers, json={})
    assert r.status_code == 202
    job_id = r.json()["job_id"]
    assert client.get(f"/v1/jobs/{job_id}", headers=headers).json()["status"] == "queued"
    run_all_jobs(app)
    job = client.get(f"/v1/jobs/{job_id}", headers=headers).json()
    assert job["status"] == "succeeded" and job["result"]["study_set_id"] == set_id
    detail = client.get(f"/v1/study-sets/{set_id}", headers=headers).json()
    assert detail["brief"]["ai_generated"] is True and detail["brief"]["label"] == "AI-generated"
    assert detail["brief"]["key_concepts"]

    # regeneration requires confirmation, and a failed regeneration keeps the old brief
    r = client.post(f"/v1/study-sets/{set_id}/brief/generate", headers=headers, json={})
    assert r.status_code == 409 and r.json()["code"] == "confirmation_required"
    adapter.fail_after = 0
    r = client.post(
        f"/v1/study-sets/{set_id}/brief/generate", headers=headers, json={"confirm_regenerate": True}
    )
    assert r.status_code == 202
    failed_job_id = r.json()["job_id"]
    run_all_jobs(app)
    failed_job = client.get(f"/v1/jobs/{failed_job_id}", headers=headers).json()
    assert failed_job["status"] == "failed" and failed_job["error"] == "provider_unavailable"
    still_there = client.get(f"/v1/study-sets/{set_id}", headers=headers).json()
    assert still_there["brief"]["ai_generated"] is True
    adapter.fail_after = None

    # practice generation + self-assessment
    r = client.post(f"/v1/study-sets/{set_id}/practice/generate", headers=headers, json={})
    assert r.status_code == 202
    run_all_jobs(app)
    detail = client.get(f"/v1/study-sets/{set_id}", headers=headers).json()
    assert len(detail["practice"]) >= 1
    practice_id = detail["practice"][0]["id"]
    r = client.patch(f"/v1/practice/{practice_id}/assessment", headers=headers, json={"assessment": "maybe"})
    assert r.status_code == 422
    r = client.patch(f"/v1/practice/{practice_id}/assessment", headers=headers, json={"assessment": "got_it"})
    assert r.status_code == 200 and r.json()["assessment"] == "got_it"
    r = client.post(f"/v1/study-sets/{set_id}/practice/generate", headers=headers, json={})
    assert r.status_code == 409

    # plan requires an exam date and confirmation before replacing sessions
    r = client.post(f"/v1/study-sets/{set_id}/plan/generate", headers=headers, json={})
    assert r.status_code == 202
    run_all_jobs(app)
    detail = client.get(f"/v1/study-sets/{set_id}", headers=headers).json()
    assert len(detail["sessions"]) == 3
    for sess in detail["sessions"]:
        when = datetime.fromisoformat(sess["date"])
        assert when <= exam and sess["duration_minutes"] >= 5
    assert detail["progress"] == {"completed": 0, "total": 3, "ratio": 0.0}

    r = client.post(f"/v1/study-sets/{set_id}/plan/generate", headers=headers, json={})
    assert r.status_code == 409 and r.json()["code"] == "confirmation_required"

    # session editing, invalid dates, and progress
    first = detail["sessions"][0]
    r = client.patch(
        f"/v1/study-sets/{set_id}/sessions/{first['id']}",
        headers=headers,
        json={"done": True},
    )
    assert r.status_code == 200 and r.json()["done"] is True
    progress = client.get(f"/v1/study-sets/{set_id}", headers=headers).json()["progress"]
    assert progress == {"completed": 1, "total": 3, "ratio": 0.3333}
    r = client.post(
        f"/v1/study-sets/{set_id}/sessions",
        headers=headers,
        json={"date": iso(exam + timedelta(days=1)), "topic": "Late", "duration_minutes": 30},
    )
    assert r.status_code == 422 and r.json()["code"] == "invalid_date"

    # workspace list has countdown, progress, and last activity
    ws = client.get("/v1/study/workspace", headers=headers).json()
    assert len(ws["items"]) == 1
    item = ws["items"][0]
    assert item["id"] == set_id and item["progress"]["total"] == 3
    assert item["exam_countdown_days"] in (9, 10) and item["last_activity"]


def test_plan_without_exam_date_is_rejected_and_set_delete_keeps_sources(api):
    app, client, adapter, headers = api()
    note = client.post("/v1/notes", headers=headers, json={"title": "Note", "body": "body text"}).json()
    s = client.post("/v1/study-sets", headers=headers, json={"title": "No date"}).json()
    r = client.post(f"/v1/study-sets/{s['id']}/plan/generate", headers=headers, json={})
    assert r.status_code == 422 and r.json()["code"] == "exam_date_required"
    src = client.post(
        f"/v1/study-sets/{s['id']}/sources", headers=headers, json={"kind": "note", "ref_id": note["id"]}
    ).json()
    assert src["available"] is True
    # study set delete keeps the source note intact
    assert client.delete(f"/v1/study-sets/{s['id']}", headers=headers).status_code == 204
    assert client.get(f"/v1/study-sets/{s['id']}", headers=headers).status_code == 404
    notes = client.get("/v1/notes", headers=headers).json()
    assert [n["id"] for n in notes["items"]] == [note["id"]]
    # practice generation on a set with a note source
    s2 = client.post("/v1/study-sets", headers=headers, json={"title": "With note"}).json()
    client.post(f"/v1/study-sets/{s2['id']}/sources", headers=headers, json={"kind": "note", "ref_id": note["id"]})
    r = client.post(f"/v1/study-sets/{s2['id']}/practice/generate", headers=headers, json={})
    assert r.status_code == 202
    run_all_jobs(app)
    assert len(client.get(f"/v1/study-sets/{s2['id']}", headers=headers).json()["practice"]) >= 1
