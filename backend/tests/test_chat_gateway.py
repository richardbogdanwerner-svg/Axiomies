import json

from fastapi.testclient import TestClient

from app.gateway import FakeAdapter


def sse_events(text: str) -> list[tuple[str, dict]]:
    events = []
    for block in text.strip().split("\n\n"):
        event = None
        data = None
        for line in block.splitlines():
            if line.startswith("event: "):
                event = line[len("event: ") :]
            elif line.startswith("data: "):
                data = json.loads(line[len("data: ") :])
        if event:
            events.append((event, data))
    return events


def test_streaming_chat_saves_history_and_usage(api):
    app, client, adapter, headers = api()
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages",
        headers=headers,
        json={"content": "Explain photosynthesis", "request_id": "req-1"},
    )
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/event-stream")
    events = sse_events(r.text)
    names = [e[0] for e in events]
    assert names[0] == "start" and "delta" in names and "complete" in names and "usage" in names
    text = "".join(d["text"] for e, d in events if e == "delta")
    assert text == "Study well."
    assert adapter.requests[0].context == []

    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assert detail["title"] == "Explain photosynthesis"
    assert [m["role"] for m in detail["messages"]] == ["user", "assistant"]
    assert detail["messages"][1]["status"] == "complete"
    usage = client.get("/v1/usage", headers=headers).json()
    assert usage["requests_used"] == 1
    assert usage["input_tokens"] > 0 and usage["output_tokens"] > 0
    assert usage["remaining_requests"] == usage["requests_limit"] - 1


def test_model_list_and_server_controlled_model(api):
    app, client, adapter, headers = api()
    r = client.get("/v1/models", headers=headers)
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 1 and items[0]["key"] == "fake-fast" and items[0]["provider"] == "fake"
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages",
        headers=headers,
        json={"content": "hello", "model_key": "not-allowed"},
    )
    assert r.status_code == 422 and r.json()["code"] == "invalid_model"

    app2, client2, _, _ = api(allowed_models=[])
    # new app has its own database; register again is handled by api fixture per call
    assert client2.get("/v1/models", headers=_headers_for(app2, client2)).json()["items"] == []


def _headers_for(app, client):
    email = "noconfig@example.com"
    client.post(
        "/v1/auth/signup",
        json={"email": email, "password": "Password1234", "password_confirmation": "Password1234"},
    )
    token = app.state.email_sender.last_for(email, "verify")
    client.post("/v1/auth/verify-email", json={"token": token})
    r = client.post("/v1/auth/signin", json={"email": email, "password": "Password1234"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_provider_notice_and_only_selected_context_sent(make_app, register):
    app, client, adapter, email = make_app()
    headers = register(app, "ctx@example.com")
    note1 = client.post("/v1/notes", headers=headers, json={"title": "Selected", "body": "alpha selected content"}).json()
    client.post("/v1/notes", headers=headers, json={"title": "Unselected", "body": "beta unselected secret"})
    preview = client.post("/v1/context/preview", headers=headers, json={"note_ids": [note1["id"]]}).json()
    assert preview["fits"] is True and preview["items"][0]["label"] == "Selected"

    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages",
        headers=headers,
        json={"content": "use my note", "context_note_ids": [note1["id"]]},
    )
    assert r.status_code == 409 and r.json()["code"] == "provider_notice_required"
    assert len(adapter.requests) == 0

    ack = client.patch("/v1/account/preferences", headers=headers, json={"provider_notice_acknowledged": True})
    assert ack.status_code == 200
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages",
        headers=headers,
        json={"content": "use my note", "context_note_ids": [note1["id"]]},
    )
    assert r.status_code == 200
    events = sse_events(r.text)
    assert events[-1][0] == "complete"
    req = adapter.requests[0]
    assert [c["label"] for c in req.context] == ["Selected"]
    assert "alpha selected content" in req.context[0]["content"]
    assert req.context[0]["trusted"] is False
    assert "beta unselected" not in json.dumps([req.messages, req.context])
    # system prompt is separate from user-selected context
    assert req.messages[0]["role"] == "system"
    assert "alpha selected content" not in req.messages[0]["content"]


def test_context_over_budget_blocks_send_without_truncation(api):
    app, client, adapter, headers = api(context_budget_tokens=60)
    long_note = client.post(
        "/v1/notes", headers=headers, json={"title": "Big", "body": "x" * 2000}
    ).json()
    client.patch("/v1/account/preferences", headers=headers, json={"provider_notice_acknowledged": True})
    preview = client.post("/v1/context/preview", headers=headers, json={"note_ids": [long_note["id"]]}).json()
    assert preview["fits"] is False and preview["total_estimated_tokens"] > preview["budget_tokens"]
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages",
        headers=headers,
        json={"content": "hi", "context_note_ids": [long_note["id"]]},
    )
    assert r.status_code == 413 and r.json()["code"] == "context_over_budget"
    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assert detail["messages"] == []
    assert len(adapter.requests) == 0
    assert client.get("/v1/usage", headers=headers).json()["requests_used"] == 0


def test_idempotent_retry_does_not_duplicate(api):
    app, client, adapter, headers = api()
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    body = {"content": "retry me", "request_id": "same-id"}
    r1 = client.post(f"/v1/conversations/{conv['id']}/messages", headers=headers, json=body)
    assert r1.status_code == 200
    r2 = client.post(f"/v1/conversations/{conv['id']}/messages", headers=headers, json=body)
    assert r2.status_code == 200
    e2 = sse_events(r2.text)
    assert "".join(d["text"] for e, d in e2 if e == "delta") == "Study well."
    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assert len(detail["messages"]) == 2
    assert len(adapter.requests) == 1
    assert client.get("/v1/usage", headers=headers).json()["requests_used"] == 1


def test_provider_failure_saves_incomplete_partial(make_app, register):
    adapter = FakeAdapter(chunks=["partial ", "answer"], fail_after=1)
    app, client, _, email = make_app(adapter=adapter)
    headers = register(app, "fail@example.com")
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "hi"})
    assert r.status_code == 200
    events = sse_events(r.text)
    names = [e[0] for e in events]
    assert "start" in names and "delta" in names and "error" in names and "complete" not in names
    err = [d for e, d in events if e == "error"][0]
    assert err["code"] == "provider_unavailable" and err["retryable"] is True
    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assistant = detail["messages"][1]
    assert assistant["status"] == "incomplete" and assistant["content"] == "partial "
    assert client.get("/v1/usage", headers=headers).json()["requests_used"] == 1


def test_note_deletion_marks_context_unavailable_and_conversation_delete(api):
    app, client, adapter, headers = api()
    note = client.post("/v1/notes", headers=headers, json={"title": "Temp", "body": "note body"}).json()
    client.patch("/v1/account/preferences", headers=headers, json={"provider_notice_acknowledged": True})
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages",
        headers=headers,
        json={"content": "use note", "context_note_ids": [note["id"]]},
    )
    assert r.status_code == 200
    assert client.delete(f"/v1/notes/{note['id']}", headers=headers).status_code == 204
    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    ctx = detail["messages"][0]["context"]
    assert ctx[0]["available"] is False and ctx[0]["label"] == "Source no longer available"
    # existing chat history is kept
    assert len(detail["messages"]) == 2
    assert client.delete(f"/v1/conversations/{conv['id']}", headers=headers).status_code == 204
    assert client.get(f"/v1/conversations/{conv['id']}", headers=headers).status_code == 404
    listed = client.get("/v1/conversations", headers=headers).json()
    assert listed["items"] == []
