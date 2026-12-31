"""Concurrent integration tests with independent sessions and transactions.

These tests use the real PostgreSQL server (pgserver) and real row locks. A
thread barrier makes the competing calls start together, close to the limit.
"""
import threading
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.deps import ApiError
from app.models import UsageEvent
from app.usage import (
    mark_usage_unknown,
    reserve_usage,
    settle_usage,
    usage_totals,
)

# 512 output tokens at this price = USD 0.10 per authorized reservation.
COST_ONE = {"key": "m", "provider": "fake", "model": "m", "input_price_per_mtok": 0.0, "output_price_per_mtok": 195.3125}


def run_together(n, fn):
    barrier = threading.Barrier(n)

    def worker(i):
        barrier.wait(timeout=15)
        try:
            return fn(i)
        except Exception as exc:  # returned to the test for assertions
            return exc

    with ThreadPoolExecutor(max_workers=n) as pool:
        return list(pool.map(worker, range(n)))


def user_id_of(client, headers):
    return client.get("/v1/account/me", headers=headers).json()["id"]


def test_concurrent_reservations_never_exceed_global_spend_cap(make_app, register):
    app, client, adapter, email = make_app(allowed_models=[COST_ONE], spend_cap=0.25)
    headers = register(app)
    uid = user_id_of(client, headers)
    sf = app.state.session_factory
    settings = app.state.settings

    def attempt(i):
        db = sf()
        try:
            ev = reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
            db.commit()
            return ("ok", ev.id, ev.cost_usd)
        except ApiError as exc:
            db.rollback()
            return ("err", exc.status, exc.code)
        finally:
            db.close()

    results = run_together(12, attempt)
    assert all(not isinstance(r, Exception) for r in results), results
    ok = [r for r in results if r[0] == "ok"]
    errs = [r for r in results if r[0] == "err"]
    # Cap 0.25 allows exactly 2 reservations of 0.10.
    assert len(ok) == 2, results
    assert len(errs) == 10
    assert all(e[1] == 503 and e[2] == "service_unavailable" for e in errs)
    assert sum(r[2] for r in ok) <= 0.25 + 1e-9

    db = sf()
    try:
        rows = db.execute(select(UsageEvent).where(UsageEvent.user_id == uid)).scalars().all()
        assert len(rows) == 2
        assert all(r.status == "reserved" for r in rows)
        assert sum(r.cost_usd for r in rows) <= 0.25 + 1e-9
    finally:
        db.close()


def test_concurrent_reservations_never_exceed_user_request_limit(make_app, register):
    app, client, adapter, email = make_app(
        allowed_models=[COST_ONE], spend_cap=100.0, free_requests_per_month=3
    )
    headers = register(app)
    uid = user_id_of(client, headers)
    sf = app.state.session_factory
    settings = app.state.settings

    def attempt(i):
        db = sf()
        try:
            reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
            db.commit()
            return ("ok",)
        except ApiError as exc:
            db.rollback()
            return ("err", exc.status, exc.code, exc.details.get("reason"))
        finally:
            db.close()

    results = run_together(10, attempt)
    assert all(not isinstance(r, Exception) for r in results), results
    ok = [r for r in results if r[0] == "ok"]
    errs = [r for r in results if r[0] == "err"]
    assert len(ok) == 3
    assert len(errs) == 7
    assert all(e[1] == 429 and e[2] == "limit_reached" and e[3] == "requests" for e in errs)

    db = sf()
    try:
        rows = db.execute(select(UsageEvent).where(UsageEvent.user_id == uid)).scalars().all()
        assert len(rows) == 3
    finally:
        db.close()


def test_concurrent_reservations_never_exceed_user_token_limit(make_app, register):
    app, client, adapter, email = make_app(
        allowed_models=[COST_ONE], spend_cap=100.0, free_requests_per_month=50, free_tokens_per_month=1000
    )
    headers = register(app)
    uid = user_id_of(client, headers)
    sf = app.state.session_factory
    settings = app.state.settings

    # Each reservation counts 100 input + 512 authorized output = 612 tokens.
    # 612 + 100 <= 1000 allows a second; 1224 + 100 > 1000 blocks the rest.
    def attempt(i):
        db = sf()
        try:
            reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
            db.commit()
            return ("ok",)
        except ApiError as exc:
            db.rollback()
            return ("err", exc.status, exc.code, exc.details.get("reason"))
        finally:
            db.close()

    results = run_together(8, attempt)
    assert all(not isinstance(r, Exception) for r in results), results
    ok = [r for r in results if r[0] == "ok"]
    errs = [r for r in results if r[0] == "err"]
    assert len(ok) == 2, results
    assert len(errs) == 6
    assert all(e[1] == 429 and e[3] == "tokens" for e in errs)


def test_concurrent_settlement_is_applied_once(make_app, register):
    app, client, adapter, email = make_app(allowed_models=[COST_ONE], spend_cap=100.0)
    headers = register(app)
    uid = user_id_of(client, headers)
    sf = app.state.session_factory
    settings = app.state.settings
    db = sf()
    try:
        ev = reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
        db.commit()
        event_id = ev.id
    finally:
        db.close()

    barrier = threading.Barrier(2)

    def settle(i):
        s = sf()
        try:
            barrier.wait(timeout=15)
            done = settle_usage(s, event_id, COST_ONE, 1000 * (i + 1), 100 * (i + 1))
            s.commit()
            return done
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(settle, range(2)))
    # Exactly one settlement wins; the other is a no-op.
    assert sorted(results) == [False, True]

    db = sf()
    try:
        ev = db.get(UsageEvent, event_id)
        assert ev.status == "settled"
        # The row matches the one winning settlement (either caller).
        assert (ev.input_tokens, ev.output_tokens) in ((1000, 100), (2000, 200))
        assert abs(ev.cost_usd - ev.output_tokens * 195.3125 / 1_000_000) < 1e-12
        totals = usage_totals(db, uid)
        assert totals["requests_used"] == 1
        assert totals["input_tokens"] == ev.input_tokens
    finally:
        db.close()


def test_expired_reservation_becomes_unknown_and_stays_counted(make_app, register):
    app, client, adapter, email = make_app(
        allowed_models=[COST_ONE], spend_cap=0.10, reservation_ttl_seconds=0
    )
    headers = register(app)
    uid = user_id_of(client, headers)
    sf = app.state.session_factory
    settings = app.state.settings
    db = sf()
    try:
        ev = reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
        db.commit()
        event_id = ev.id
    finally:
        db.close()

    db = sf()
    try:
        # A later reservation call expires the stale row first. The cap only
        # fits one request, so the unknown row still blocks a new one.
        with __import__("pytest").raises(ApiError) as info:
            reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
        assert info.value.status == 503
        db.rollback()
        ev = db.get(UsageEvent, event_id)
        assert ev.status == "unknown"
        assert ev.unknown_at is not None
        # Fail closed: the authorized estimate is still counted.
        assert abs(ev.cost_usd - 0.1) < 1e-9
        totals = usage_totals(db, uid)
        assert totals["requests_used"] == 1
        assert abs(totals["cost_usd"] - 0.1) < 1e-9
    finally:
        db.close()


def test_unknown_outcome_keeps_reserved_cost_and_blocks_cap(make_app, register):
    app, client, adapter, email = make_app(allowed_models=[COST_ONE], spend_cap=0.15)
    headers = register(app)
    uid = user_id_of(client, headers)
    sf = app.state.session_factory
    settings = app.state.settings
    db = sf()
    try:
        ev = reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
        db.commit()
        event_id = ev.id
        assert mark_usage_unknown(db, ev) is True
        assert mark_usage_unknown(db, ev) is False  # idempotent
        db.commit()
    finally:
        db.close()

    db = sf()
    try:
        # Unknown outcome keeps the 0.10 estimate: 0.10 + 0.10 > 0.15 blocks.
        with __import__("pytest").raises(ApiError) as info:
            reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
        assert info.value.status == 503
        db.rollback()
        # Late real provider usage may replace the unknown estimate once.
        assert settle_usage(db, event_id, COST_ONE, 50, 10) is True
        assert settle_usage(db, event_id, COST_ONE, 999, 999) is False
        db.commit()
        ev = db.get(UsageEvent, event_id)
        assert ev.status == "settled" and ev.cost_usd < 0.01
        # Actual cost was small, so one more reservation now fits the cap.
        ev2 = reserve_usage(db, uid, "chat", settings, COST_ONE, 100, 512)
        assert abs(ev2.cost_usd - 0.1) < 1e-9
        db.commit()
    finally:
        db.close()


def test_concurrent_chat_requests_respect_spend_cap(make_app, register):
    from app.gateway import ProviderAdapter

    gate = threading.Event()

    class GatedAdapter(ProviderAdapter):
        name = "fake"

        def __init__(self):
            self.requests = []

        def stream(self, request):
            self.requests.append(request)
            yield "ok "
            # Hold the first two reservations open while the others compete.
            gate.wait(timeout=5)
            yield "answer"

    adapter = GatedAdapter()
    app, client, adapter, email = make_app(
        adapter=adapter, allowed_models=[COST_ONE], spend_cap=0.25, free_requests_per_month=100
    )
    headers = register(app)
    conv = client.post("/v1/conversations", headers=headers, json={}).json()

    def send(i):
        c = TestClient(app)
        r = c.post(
            f"/v1/conversations/{conv['id']}/messages",
            headers=headers,
            json={"content": f"question {i}"},
        )
        return r.status_code

    # Open the gate after the blocked requests have already been rejected.
    timer = threading.Timer(1.5, gate.set)
    timer.start()
    try:
        statuses = run_together(8, send)
    finally:
        gate.set()
        timer.cancel()
    assert all(not isinstance(s, Exception) for s in statuses), statuses
    assert statuses.count(200) == 2, statuses
    assert statuses.count(503) == 6, statuses
    assert len(adapter.requests) == 2

    db = app.state.session_factory()
    try:
        rows = db.execute(select(UsageEvent)).scalars().all()
        assert len(rows) == 2
        assert sum(r.cost_usd for r in rows) <= 0.25 + 1e-9
        assert all(r.status == "settled" for r in rows)
    finally:
        db.close()

    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assert len(detail["messages"]) == 4  # 2 user + 2 assistant


def test_concurrent_duplicate_request_id_creates_one_request(make_app, register):
    from app.gateway import FakeAdapter

    adapter = FakeAdapter(chunks=["answer"])
    app, client, adapter, email = make_app(adapter=adapter, allowed_models=[COST_ONE], spend_cap=100.0)
    headers = register(app)
    conv = client.post("/v1/conversations", headers=headers, json={}).json()
    url = f"/v1/conversations/{conv['id']}/messages"

    # Hold the stream generator so both duplicate submissions overlap before
    # the assistant row exists.
    barrier = threading.Barrier(4)

    def send(i):
        c = TestClient(app)
        barrier.wait(timeout=15)
        r = c.post(url, headers=headers, json={"content": "same", "request_id": "dup-1"})
        return r.status_code

    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(send, range(4)))
    assert all(s in (200, 409) for s in statuses), statuses
    assert 500 not in statuses
    assert len(adapter.requests) == 1

    db = app.state.session_factory()
    try:
        rows = db.execute(select(UsageEvent)).scalars().all()
        assert len(rows) == 1
    finally:
        db.close()
    detail = client.get(f"/v1/conversations/{conv['id']}", headers=headers).json()
    assert [m["role"] for m in detail["messages"]] == ["user", "assistant"]


def test_concurrent_refresh_same_token_revokes_family(make_app, register):
    adapter = None
    app, client, adapter, email = make_app()
    headers = register(app)
    signin = client.post(
        "/v1/auth/signin", json={"email": "student@example.com", "password": "Password1234"}
    )
    refresh_token = signin.json()["refresh_token"]

    def do_refresh(i):
        c = TestClient(app)
        r = c.post("/v1/auth/refresh", json={"refresh_token": refresh_token})
        return r.status_code

    statuses = run_together(2, do_refresh)
    assert sorted(statuses) == [200, 401], statuses
    # The reuse branch revokes the whole family, including any token issued by
    # the one successful rotation.
    assert client.get("/v1/account/me", headers=headers).status_code == 401
