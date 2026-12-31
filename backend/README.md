# AXIOMIES Backend (MVP)

FastAPI modular monolith for the AXIOMIES closed beta MVP. It implements the Phase 1 API contract for accounts, documents, notes, study workspace, chat streaming, usage and limits, jobs, and export.

**State:** local tests pass against PostgreSQL 16.2. No real AI provider, cloud resource, account, credential, or spend is configured. The only gateway adapter is `FakeAdapter` for tests.

## Requirements

- Python 3.12
- PostgreSQL (the tests start a local PostgreSQL 16.2 server through `pgserver`)

## Install

```
python -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements-dev.txt
```

Pinned versions were read from PyPI on 2026-12-31 (see `requirements.txt`).

## Run the tests

```
cd backend
pytest -q
```

The test fixture creates a temporary PostgreSQL database, applies the schema, and runs the API through FastAPI's test client. No network access is needed.

## Run the API locally

```
cd backend
export AXIOMIES_DATABASE_URL="postgresql+psycopg://user@localhost/axiomies"
export AXIOMIES_STORAGE_DIR="./storage"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Health endpoints: `/healthz`, `/readyz`.

## Safe defaults

- `AXIOMIES_ALLOWED_MODELS` = `[]`: no AI model allowed.
- `AXIOMIES_GLOBAL_MONTHLY_SPEND_CAP_USD` = `0`: fail closed.
- `AXIOMIES_FREE_REQUESTS_PER_MONTH` = `50`, `AXIOMIES_FREE_TOKENS_PER_MONTH` = `200000`: configurable placeholders, not owner-approved pricing.
- No provider API keys are read. Real provider adapters are not included until OPEN-03 access and budget are approved.

## Retention and hosting values

The OPEN-05 values (30-day purge, 35-day backups, 30-day content-free logs, 90-day audit metadata) and the OPEN-06 direction (Singapore, USD 100/month cap, no purchase) are recorded in `app/config.py` and `docs/decisions/OWNER_DECISIONS_2026-12-31.md`. The background purge/backup jobs are not scheduled because no deployment exists.
