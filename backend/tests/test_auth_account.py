import pytest


def test_health_and_correlation_id(make_app):
    app, client, _, _ = make_app()
    r = client.get("/healthz")
    assert r.status_code == 200 and r.json() == {"status": "ok"}
    assert r.headers.get("X-Request-Id")
    r = client.get("/readyz")
    assert r.status_code == 200 and r.json() == {"status": "ready"}


def test_signup_validation_and_verification(make_app):
    app, client, _, _ = make_app()
    # weak password with a specific reason
    r = client.post(
        "/v1/auth/signup",
        json={"email": "a@example.com", "password": "short", "password_confirmation": "short"},
    )
    assert r.status_code == 422
    assert r.json()["code"] == "weak_password"
    assert r.json()["details"]["reason"] == "too_short"

    r = client.post(
        "/v1/auth/signup",
        json={"email": "a@example.com", "password": "Password1234", "password_confirmation": "Password1234"},
    )
    assert r.status_code == 201
    # sign-in before verification is blocked
    r = client.post("/v1/auth/signin", json={"email": "a@example.com", "password": "Password1234"})
    assert r.status_code == 403 and r.json()["code"] == "email_not_verified"

    # resend is rate limited
    r = client.post("/v1/auth/resend-verification", json={"email": "a@example.com"})
    assert r.status_code == 429 and r.json()["code"] == "resend_too_soon"

    token = app.state.email_sender.last_for("a@example.com", "verify")
    r = client.post("/v1/auth/verify-email", json={"token": token})
    assert r.status_code == 200
    r = client.post("/v1/auth/verify-email", json={"token": token})
    assert r.status_code == 400 and r.json()["code"] == "invalid_token"

    r = client.post("/v1/auth/signin", json={"email": "a@example.com", "password": "Password1234"})
    assert r.status_code == 200
    data = r.json()
    assert data["token_type"] == "bearer" and data["access_token"] and data["refresh_token"]
    me = client.get("/v1/account/me", headers={"Authorization": f"Bearer {data['access_token']}"})
    assert me.status_code == 200 and me.json()["email"] == "a@example.com" and me.json()["plan"] == "free"


def test_refresh_rotation_reuse_and_signout(make_app, register):
    app, _, _, _ = make_app()
    headers = register(app)
    r = app.state.email_sender
    assert r is not None

    client = __import__("fastapi.testclient", fromlist=["TestClient"]).TestClient(app)
    signin = client.post("/v1/auth/signin", json={"email": "student@example.com", "password": "Password1234"})
    tokens = signin.json()
    r1 = client.post("/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r1.status_code == 200
    new_tokens = r1.json()
    assert new_tokens["refresh_token"] != tokens["refresh_token"]
    # reuse of the old refresh token fails safely and revokes the session family
    r2 = client.post("/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r2.status_code == 401 and r2.json()["code"] == "invalid_refresh"
    me = client.get("/v1/account/me", headers={"Authorization": f"Bearer {new_tokens['access_token']}"})
    assert me.status_code == 401 and me.json()["code"] == "invalid_session"

    # sign out revokes the current token
    signin2 = client.post("/v1/auth/signin", json={"email": "student@example.com", "password": "Password1234"})
    h2 = {"Authorization": f"Bearer {signin2.json()['access_token']}"}
    assert client.post("/v1/auth/signout", headers=h2).status_code == 204
    assert client.get("/v1/account/me", headers=h2).status_code == 401
    assert headers  # fixture returned a header for the verified user


def test_password_reset_generic_and_revokes_sessions(make_app, register):
    app, _, _, _ = make_app()
    headers = register(app)
    client = __import__("fastapi.testclient", fromlist=["TestClient"]).TestClient(app)

    r = client.post("/v1/auth/password-reset/request", json={"email": "nobody@example.com"})
    assert r.status_code == 202 and r.json() == {"status": "accepted"}

    r = client.post("/v1/auth/password-reset/request", json={"email": "student@example.com"})
    assert r.status_code == 202
    token = app.state.email_sender.last_for("student@example.com", "reset")
    r = client.post("/v1/auth/password-reset/confirm", json={"token": token, "new_password": "short"})
    assert r.status_code == 422 and r.json()["code"] == "weak_password"
    r = client.post(
        "/v1/auth/password-reset/confirm",
        json={"token": token, "new_password": "NewPassword5678"},
    )
    assert r.status_code == 200 and r.json()["reset"] is True
    assert client.get("/v1/account/me", headers=headers).status_code == 401
    assert client.post(
        "/v1/auth/signin", json={"email": "student@example.com", "password": "Password1234"}
    ).status_code == 401
    assert client.post(
        "/v1/auth/signin", json={"email": "student@example.com", "password": "NewPassword5678"}
    ).status_code == 200


def test_preferences_correct_email_and_account_delete(make_app, register):
    app, _, _, _ = make_app()
    headers = register(app)
    client = __import__("fastapi.testclient", fromlist=["TestClient"]).TestClient(app)

    r = client.get("/v1/account/preferences", headers=headers)
    assert r.status_code == 200 and r.json()["provider_notice_acknowledged"] is False
    r = client.patch(
        "/v1/account/preferences",
        headers=headers,
        json={"locale": "en", "theme": "dark", "provider_notice_acknowledged": True},
    )
    assert r.status_code == 200
    assert r.json()["locale"] == "en" and r.json()["provider_notice_acknowledged"] is True

    r = client.post(
        "/v1/account/correct-email",
        headers=headers,
        json={"password": "wrong-password", "new_email": "new@example.com"},
    )
    assert r.status_code == 401 and r.json()["code"] == "reauthentication_required"
    r = client.post(
        "/v1/account/correct-email",
        headers=headers,
        json={"password": "Password1234", "new_email": "new@example.com"},
    )
    assert r.status_code == 200 and r.json()["verification_required"] is True
    # sessions revoked; old address no longer signs in
    assert client.get("/v1/account/me", headers=headers).status_code == 401
    assert client.post(
        "/v1/auth/signin", json={"email": "student@example.com", "password": "Password1234"}
    ).status_code == 401
    token = app.state.email_sender.last_for("new@example.com", "verify")
    assert client.post("/v1/auth/verify-email", json={"token": token}).status_code == 200
    signin = client.post("/v1/auth/signin", json={"email": "new@example.com", "password": "Password1234"})
    assert signin.status_code == 200
    headers = {"Authorization": f"Bearer {signin.json()['access_token']}"}

    r = client.post(
        "/v1/account/delete", headers=headers, json={"password": "Password1234", "confirm": "nope"}
    )
    assert r.status_code == 422 and r.json()["code"] == "confirmation_required"
    r = client.post(
        "/v1/account/delete", headers=headers, json={"password": "Password1234", "confirm": "DELETE"}
    )
    assert r.status_code == 200 and r.json()["deleted"] is True
    assert client.get("/v1/account/me", headers=headers).status_code == 401
    assert client.post(
        "/v1/auth/signin", json={"email": "new@example.com", "password": "Password1234"}
    ).status_code == 401


def test_plan_endpoint_reports_free_beta(make_app, register):
    app, _, _, _ = make_app(free_requests_per_month=7, free_tokens_per_month=900)
    headers = register(app)
    client = __import__("fastapi.testclient", fromlist=["TestClient"]).TestClient(app)
    r = client.get("/v1/plan", headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert body["plan"] == "free" and body["purchases_enabled"] is False
    assert body["entitlements"] == {"requests_per_month": 7, "tokens_per_month": 900}
