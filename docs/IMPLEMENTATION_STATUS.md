# AXIOMIES — Implementation Status (Phases 1–8)

**Last updated:** 2026-12-31  \
**Repository:** `richardbogdanwerner-svg/Axiomies`  \
**Phase 1:** merged at `62d7b21`  \
**Backend tests:** 28 passed locally against PostgreSQL 16.2 (pgserver) on 2026-12-31

This file records what was built after Phase 1 sign-off. It uses the honesty rule: implemented, tested, committed, and merged are different states.

## 1. Phase status

| Phase | Deliverable | State | Notes |
| --- | --- | --- | --- |
| 1 | Architecture package | Merged, owner signed off 2026-12-31 | PR #2 merged at `62d7b218914dd787d940b3444aac9276287ac4a1` |
| 2 | Design system and core screens | Design docs and Compose source written; not built or reviewed on a device | No JDK/Gradle/Android SDK in this environment; V2 student test skipped and recorded as not done |
| 3 | AI gateway, chat, history, model choice, usage | Backend implemented and tested with fake adapter | No real provider adapter, account, key, or spend |
| 4 | Upload, extraction, context, notes, search | Backend implemented and tested (TXT, Markdown, PDF text layer, scanned-PDF failure) | No OCR; no object storage provider |
| 5 | Signature study workflow | Backend implemented and tested end to end: study set, brief, practice, plan, sessions, progress | Android screens not built |
| 6 | Entitlements, limits, cost controls | Backend implemented and tested: server-authoritative requests, tokens, global spend cap fail closed | Free-plan limit values are configurable defaults, not an owner-approved pricing decision; no payments |
| 7 | Ecosystem and external integrations | Not built, by scope | `MVP_SCOPE.md` keeps automation and ecosystem out of the MVP; the Phase 7 gate needs measured core reliability first |
| 8 | Quality and beta preparation | Partial: local backend tests, CI workflow, design/QA/beta-readiness docs | Android build, cloud deployment, legal, student tests, provider access, and release signing are not done |

## 2. Backend implementation map

Code is under `backend/` (FastAPI + SQLAlchemy 2 + PostgreSQL via psycopg 3).

| Area | Files |
| --- | --- |
| App wiring, config, health, correlation ids | `app/main.py`, `app/config.py`, `app/db.py` |
| Models | `app/models.py` |
| Auth, account, retention-safe deletion, export | `app/auth_routes.py`, `app/account_routes.py` |
| Documents, upload type check, context preview | `app/document_routes.py`, `app/context_util.py`, `app/storage.py` |
| Notes and search | `app/note_routes.py` |
| Study workspace and jobs | `app/study_routes.py`, `app/jobs.py` |
| Chat streaming, models, conversations | `app/chat_routes.py` |
| Gateway contract and fake adapter | `app/gateway.py` |
| Usage, limits, spend cap | `app/usage.py` |
| Password, token, email helpers | `app/security.py` |

### Test evidence (local, 2026-12-31)

`cd backend && pytest -q` -> **28 passed** against PostgreSQL 16.2 started by `pgserver`. Tests cover:

- Health, readiness, correlation id; signup validation, verification, resend rate limit.
- Refresh token rotation and reuse detection (family revocation), signout, password reset.
- Preferences, provider notice acknowledgment, email correction, account deletion.
- Cross-user access returns 404 for notes, study sets, conversations, documents, context preview, jobs, export jobs.
- Streaming chat events, saved history, auto title, model allowlist, server-controlled model.
- Provider notice gate, only selected context sent (unselected content never sent), system prompt separate from context.
- Context over budget blocks before send with no truncation; idempotent retry creates no duplicate message or usage.
- Provider failure saves partial answer as incomplete; deleted note shows as unavailable in old chat.
- Request limit, token limit, global spend cap fail-closed 503, usage values from server; client-supplied plan values ignored.
- TXT, Markdown, text-layer PDF and scanned blank PDF handling; file type from content; size limit; notes CRUD and search.
- Full study workflow: study set, sources, brief job, failed regeneration keeps old brief, practice, self-assessment, plan sessions, progress, workspace list.
- Export job: async, not-ready 409, owner-only download, JSON with conversations, notes, study sets, documents, files, usage.

### What is not tested

- Android code was not compiled, run, or visually reviewed.
- No test runs against a real provider, cloud storage, managed secrets, or TLS endpoint.
- No backup/restore test was run (no deployed database storage).
- No penetration test or load test was run.
- No test verifies PostgreSQL row-level locking under true parallel workers; the worker uses `FOR UPDATE SKIP LOCKED` and runs in the local tests.

## 3. Configuration and fail-closed defaults

- `AXIOMIES_ALLOWED_MODELS` defaults to `[]`. No model is allowed by default.
- `AXIOMIES_GLOBAL_MONTHLY_SPEND_CAP_USD` defaults to `0` (fail closed). The owner has not set an evaluation or production spend cap.
- Free-plan limits default to 50 requests and 200,000 tokens per month. These are configurable defaults, not approved pricing.
- `AXIOMIES_STORAGE_DIR` is local private storage for dev/tests; no public URL exists.
- No provider API keys are read or used anywhere in the code.

## 4. Open items carried forward

See [OWNER_DECISIONS_2026-12-31.md](decisions/OWNER_DECISIONS_2026-12-31.md) and [BETA_READINESS.md](phase-8/BETA_READINESS.md). The most important open items are: Android build and device testing, cloud hosting and secrets, backups and restore test, real provider access and evaluation, OPEN-04 legal documents, OPEN-07 email provider, OPEN-09 Play release, and real student validation.
