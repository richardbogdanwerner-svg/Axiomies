import tempfile
from pathlib import Path

import pgserver
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.config import Settings
from app.db import Base
from app.gateway import FakeAdapter, Gateway
from app.main import create_app
from app.security import MemoryEmailSender

DEFAULT_MODELS = [
    {
        "key": "fake-fast",
        "provider": "fake",
        "model": "fake-fast",
        "display_name": "Fake Fast",
        "speed_depth": "fast",
        "input_price_per_mtok": 1.0,
        "output_price_per_mtok": 2.0,
    }
]


@pytest.fixture(scope="session")
def pg_uri():
    data_dir = tempfile.mkdtemp(prefix="axiomies-pg-")
    server = pgserver.get_server(data_dir)
    uri = server.get_uri().replace("postgresql://", "postgresql+psycopg://", 1)
    yield uri
    server.cleanup()


@pytest.fixture
def make_app(pg_uri, tmp_path):
    created = []

    def _make(adapter=None, **overrides):
        engine = create_engine(pg_uri, future=True)
        created.append(engine)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        allowed = overrides.pop("allowed_models", DEFAULT_MODELS)
        settings = Settings(
            database_url=pg_uri,
            storage_dir=str(tmp_path / "storage"),
            allowed_models=allowed,
            global_monthly_spend_cap_usd=overrides.pop("spend_cap", 100.0),
            **overrides,
        )
        adapter = adapter or FakeAdapter()
        email = MemoryEmailSender()
        app = create_app(
            settings=settings,
            engine=engine,
            gateway=Gateway({"fake": adapter}),
            email_sender=email,
        )
        app.state.adapter = adapter
        client = TestClient(app)
        return app, client, adapter, email

    yield _make
    for engine in created:
        engine.dispose()


@pytest.fixture
def register(make_app):
    def _register(app, email="student@example.com", password="Password1234"):
        client = TestClient(app)
        r = client.post(
            "/v1/auth/signup",
            json={"email": email, "password": password, "password_confirmation": password},
        )
        assert r.status_code == 201, r.text
        token = app.state.email_sender.last_for(email, "verify")
        r = client.post("/v1/auth/verify-email", json={"token": token})
        assert r.status_code == 200, r.text
        r = client.post("/v1/auth/signin", json={"email": email, "password": password})
        assert r.status_code == 200, r.text
        return {"Authorization": "Bearer " + r.json()["access_token"]}

    return _register


@pytest.fixture
def api(make_app, register):
    def _api(**overrides):
        app, client, adapter, email = make_app(**overrides)
        headers = register(app)
        return app, client, adapter, headers

    return _api
