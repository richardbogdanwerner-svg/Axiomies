def test_request_limit_blocks_before_send(api):
    app, client, adapter, headers = api(free_requests_per_month=1)
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    assert client.post(
        f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "first"}
    ).status_code == 200
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "second"}
    )
    assert r.status_code == 429
    body = r.json()
    assert body["code"] == "limit_reached"
    assert body["details"]["reason"] == "requests" and body["details"]["reset_at"]
    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assert len(detail["messages"]) == 2  # blocked before saving a user message
    assert len(adapter.requests) == 1
    usage = client.get("/v1/usage", headers=headers).json()
    assert usage["requests_used"] == 1 and usage["remaining_requests"] == 0


def test_token_limit_blocks_before_send(api):
    app, client, adapter, headers = api(free_requests_per_month=10, free_tokens_per_month=5)
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "hello there"}
    )
    assert r.status_code == 429
    assert r.json()["details"]["reason"] == "tokens"
    assert len(adapter.requests) == 0
    assert client.get("/v1/usage", headers=headers).json()["requests_used"] == 0


def test_global_spend_cap_fails_closed_with_service_unavailable(api):
    app, client, adapter, headers = api(spend_cap=0.0)
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    r = client.post(
        f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "hello"}
    )
    assert r.status_code == 503
    assert r.json()["code"] == "service_unavailable"
    assert r.json()["code"] != "limit_reached"
    assert len(adapter.requests) == 0
    assert client.get("/v1/usage", headers=headers).json()["requests_used"] == 0
    # study content remains readable when AI is blocked by a cap
    note = client.post("/v1/notes", headers=headers, json={"title": "Readable", "body": "still here"})
    assert note.status_code == 201
    assert client.get("/v1/notes", headers=headers).status_code == 200
    set_resp = client.post("/v1/study-sets", headers=headers, json={"title": "Still readable"})
    assert set_resp.status_code == 201
    assert client.get(f"/v1/study-sets/{set_resp.json()['id']}", headers=headers).status_code == 200


def test_usage_screen_values_come_from_server(api):
    app, client, adapter, headers = api(free_requests_per_month=5, free_tokens_per_month=10_000)
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    client.post(f"/v1/conversations/{conv['id']}/messages", headers=headers, json={"content": "hello"})
    usage = client.get("/v1/usage", headers=headers).json()
    assert usage["plan"] == "free"
    assert usage["period_start"] and usage["reset_at"] > usage["period_start"]
    assert usage["requests_used"] == 1
    assert usage["input_tokens"] > 0 and usage["output_tokens"] > 0
    assert usage["remaining_requests"] == 4
    assert usage["remaining_tokens"] == 10_000 - usage["input_tokens"] - usage["output_tokens"]
    # client-supplied plan/usage values are ignored
    r = client.get("/v1/usage?plan=pro&requests_used=0", headers=headers)
    assert r.json()["plan"] == "free" and r.json()["requests_used"] == 1
