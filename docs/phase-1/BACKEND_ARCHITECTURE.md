# AXIOMIES — Phase 1 Backend Architecture

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `API_CONTRACT.md`, `AI_GATEWAY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `ANDROID_ARCHITECTURE.md`, `PRODUCT_REQUIREMENTS.md`, `MVP_SCOPE.md`, `USER_WORKFLOWS.md`

This document proposes the backend architecture for the AXIOMIES closed beta. It answers P1.3: what the server is, how it is organized, and how it supports auth, documents, study, chat, usage, limits, jobs, files, and observability without adding unnecessary services.

The backend is a modular monolith in Python and FastAPI with PostgreSQL. One service hosts the API and background workers. The AI gateway is a distinct module inside that service. Nothing in this document selects a provider, activates a service, or spends money.

## 1. Goals for the backend

1. **Server authority.** Identity, authorization, entitlements, usage, limits, and cost controls are enforced on the server.
2. **Coherence.** The same service owns the API, background work, and gateway so transactions, ownership, and audit are easier to reason about.
3. **Simple operations.** One deployable unit, one database, one worker, no queue platform, no Redis, no microservice mesh for the MVP.
4. **Safety with untrusted input.** Uploads, extracted text, and selected context are handled as untrusted.
5. **Honest failure.** Streaming, jobs, uploads, usage, and limits have explicit states and no fake success.

## 2. Runtime shape

```
[Android app] --HTTPS--> [AXIOMIES backend service (FastAPI)]
                              |
                              +-- REST API
                              +-- SSE streaming
                              +-- file upload and processing
                              +-- AI gateway module (provider adapters)
                              +-- background worker process
                              |
              +---------------+---------------+
              |               |               |
         [PostgreSQL]   [encrypted object storage]   [managed secret store]
              |               |               |
         [transactional email provider] (provider not selected, OPEN-07)
```

The backend and worker run from the same codebase and the same deployment artifact. The worker is a separate process entry point, not a separate service.

## 3. Language, framework, and runtime

| Choice | Decision | Reason |
| --- | --- | --- |
| Language | Python | Good fit for FastAPI, async IO, data handling, and future evaluation tooling. Matches the planned development workflow. |
| Framework | FastAPI | Strong request validation, OpenAPI generation, async support, and clear handler structure. Fits the REST + SSE contract. |
| Database | PostgreSQL | Transactions, JSON columns, full-text search, constraints, and mature operational tooling. Supports the data model in `DATABASE_ARCHITECTURE.md`. |
| Background work | PostgreSQL-backed job table + worker process | Durable, re-runnable jobs without a queue platform. Matches the "recoverable status" requirement and avoids an unnecessary infrastructure dependency. |
| Object storage | Abstracted encrypted object storage | Needed for uploaded files, extracted text, exports, and backups. Backend is not coupled to one provider in Phase 1. |
| Secrets | Server-side secret manager | `PRIV-03`. Provider keys, DB credentials, signing keys, and email secrets stay server-side. |
| Email | Email sending behind an interface | `OPEN-07` leaves the provider open. The backend sends verification, reset, and notice emails through an adapter. |

Exact dependency versions are pinned in implementation from official sources. This architecture does not assume specific version numbers.

## 4. Modular monolith boundaries

The backend is one service with clean internal modules. Modules are separated by responsibility, not by deployment.

Proposed modules:

- **Identity and accounts.** Sign-up, sign-in, session renewal, sign out, password reset, account deletion request, email correction.
- **Documents.** Upload, validation, processing, status, preview, deletion.
- **Notes.** Saved notes, attachment as context, edit, delete.
- **Study workspace.** Study sets, sources, brief generation, practice generation, plan generation, sessions, progress, reminders metadata.
- **Conversations and messages.** Chat, streaming, history, titles, deletion, context links.
- **AI gateway.** Provider adapters, model selection, normalization, streaming, errors, retries, usage, cost controls, context assembly.
- **Context and retrieval.** Document chunking metadata, lexical retrieval, context preview and assembly.
- **Usage and entitlements.** Allowance, reservations, settlement, limits, global cap checks.
- **Export.** Account-data export job.
- **Settings and preferences.** User preferences, provider notice acknowledgment.
- **Infrastructure.** Storage adapter, email adapter, secret access, logging, health checks, migrations.
- **Shared kernel.** Domain errors, contracts, auth context, common utilities.

This modular structure supports review and later change without requiring a microservice split.

## 5. Request flow

A typical request flows like this:

1. Edge terminates TLS.
2. Backend receives the request with an access token.
3. Auth middleware resolves the user and session.
4. The handler authorizes the action against the user's own objects.
5. Validation, domain rules, and entitlement checks run.
6. For AI actions, the gateway reserves usage, assembles selected context, calls the provider adapter, streams or returns the result, and settles usage.
7. For file and study jobs, the API creates a job and returns its identifier and status; the worker processes it.
8. The response uses the contract error shape in `API_CONTRACT.md`.

Cross-user access returns 404, not a leak of existence.

## 6. Authentication and authorization

### 6.1 Authentication

- Email + password with email verification before the first AI request (`ACC-01`).
- Sign-in, session restore, and sign out (`ACC-02`).
- Password reset with a time-limited, single-use token or code (`ACC-03`).
- Account deletion in-app with explicit confirmation; the account becomes inaccessible immediately and data is purged per the owner-approved retention model (`ACC-04`).
- Passwords are stored only as a slow hash.
- Weak passwords are rejected with a specific reason.

Session design is proposed as:

- A short-lived access token for request authorization.
- A rotating refresh token for session renewal.
- Revocation on sign out, account deletion, and password reset.
- Refresh-token reuse detection to invalidate a family of sessions when a token is reused.

Exact hashing parameters and session lifetimes are server configuration. They are not invented as fixed product law here.

### 6.2 Authorization

- Every object is owned by a user.
- Every request is authorized server-side (`ACC-05`).
- Repository and service layers enforce ownership.
- Cross-user access returns 404.
- The client never supplies a user identity for authorization.

### 6.3 Entitlements

- The server computes the user's plan and entitlements (`BILL-02`).
- Client-supplied plan, balance, or credit values are ignored.
- AI actions check entitlements before sending.
- When a limit is reached, the action is blocked before sending with the reason and reset time (`USE-02`).

## 7. File upload and processing

Uploads are untrusted input.

### 7.1 Upload contract

- Allowed types: PDF with a text layer, TXT, Markdown (`PD-06`, `DOC-01`).
- Type is verified from content, not only extension (`DOC-01`).
- Size and count limits come from the server.
- Upload shows progress in the app; the backend returns processing status.

### 7.2 Processing

- PDF processing extracts text from the text layer.
- Scanned or image-only PDFs fail with a clear message that OCR is not supported in the beta (`DOC-03`). No fake "ready" state.
- Very long documents are chunked server-side for context selection and search.
- Processing status values: queued, processing, ready, failed (`DOC-02`).
- Ready shows extracted character count and a short text preview.
- Failed states the reason and whether retry is possible.

### 7.3 Safety

- File content is treated as untrusted.
- Processing runs in a constrained worker path.
- Time, memory, and input-size limits are applied.
- PDF features that are not needed for text extraction are not treated as trusted editable content.
- Original files are stored in encrypted object storage.
- Extracted text is stored where the architecture puts it, with encryption at rest as required by `PRIV-01`.

## 8. Background jobs

Some work is too long, too retry-sensitive, or too independent of the request to run inline.

### 8.1 Job model

- A job is created by the API and returned with an identifier.
- The client polls or refreshes job status.
- The worker claims jobs using a database-backed lock with `SKIP LOCKED`.
- Jobs are re-runnable and idempotent where required.
- Stale or stuck jobs are handled by a cleanup path.

### 8.2 Jobs in scope for the MVP

- Document processing and extraction.
- Study brief generation.
- Practice question generation.
- Study plan generation.
- Account-data export.

### 8.3 Streaming chat

Chat is interactive and streamed through SSE in the API process with checkpoints and explicit partial states. It is not forced into the durable job model unless that becomes necessary later.

### 8.4 Why not a queue platform

- A database-backed queue is simple, durable, and avoids a new infrastructure dependency for MVP load.
- Redis, Celery, or a managed queue platform add operational complexity before there is measured need.

## 9. Usage, plans, and limits

### 9.1 Usage accounting

- `USE-01`: usage screen shows plan, period, reset time, requests used, input and output tokens, and remaining allowance.
- Values come from the server; refresh reflects settled usage.
- Usage accounting uses reservations before a provider call and settlement after.
- Provider attempts are tracked separately from user allowance so cost can be tracked honestly.

### 9.2 Limits

- `USE-02`: when a limit is reached, the AI action is blocked before sending with the reason and reset time.
- The server rejects any bypass even if the app is modified.
- `OPS-02`: global AI spend cap and per-user limits are enforced server-side and fail closed.
- Admin/operator configuration is not exposed in the Android app.

### 9.3 Plans

- `BILL-01`: plan screen shows current plan and real plan details from the server.
- During beta, the Free plan is the only active plan.
- Purchase controls are absent or clearly disabled; no fake checkout, no fake upgrade.
- `BILL-02`: server computes the user's plan and entitlements.

Exact Free plan entitlements are to be confirmed with the owner. The design supports configurable entitlements but does not invent them here.

## 10. Localization and response behavior

- Responses and error messages in the user's selected language when the contract supports localized messages (`ONB-01`, `CHAT-07`).
- Provider and network errors are localized with an actionable next step (`CHAT-06`).
- The backend does not send raw provider errors to the client.
- Untrusted content is never reflected as executable UI logic.

## 11. Observability

- `OPS-01`: backend exposes health checks and structured logs with request correlation IDs.
- Message content, documents, passwords, and tokens are never written to logs.
- Observability includes latency, provider error rate, token usage, and cost metrics where relevant.
- Alerts are designed for spending and error spikes (`OPS-02` and observability requirements).

Logging is content-free by design. If a later reader sees a suggestion that full payloads should be logged "for debugging," that is a defect against `OPS-01`.

## 12. Configuration and secrets

- Configuration is environment-driven, with secrets from the server-side secret manager.
- Development, beta, and production secrets are separate (`PRIV-03`).
- Rotation is documented and triggered on a schedule and after suspected exposure.
- No secrets are in the repository, build artifacts, logs, or error messages.

## 13. Why this backend and not another

| Option | Considered | Why rejected for MVP |
| --- | --- | --- |
| Multi-service backend | Considered | Adds deployment, coordination, and failure-mode complexity before there is measured load. |
| Serverless-first backend | Considered | Can be appropriate later, but the MVP benefits from a simple modular monolith with transactions and a single worker. |
| NoSQL only | Considered | PostgreSQL gives transactions, JSON columns, text search, and strong constraints for the MVP model. |
| Queue platform (Redis/Celery/managed queue) | Considered | Adds an infrastructure dependency that is not justified for MVP load. |
| Admin console | Considered | Out of MVP scope per `MVP_SCOPE.md`; operator work is scripts and database access. |
| Push notification infrastructure | Considered | Out of MVP scope; local reminders only. |

## 14. Diagram: backend internal shape

```
[HTTPS edge]
     |
[FastAPI backend service]
   +----------+-------------------+-------------------+-----------+
   | Identity | Documents | Study workspace | Conversations |
   +----------+-------------------+-------------------+-----------+
   | Notes | Context & retrieval | Usage & entitlements | Export |
   +----------+-------------------+-------------------+-----------+
   | AI gateway module | Settings | Infrastructure helpers |
   +----------+-------------------+-------------------+-----------+
   | PostgreSQL | encrypted object storage | secret manager | email adapter |
```

This diagram matches the text above. It shows internal modules, not a microservice topology.

## 15. Non-goals for the backend in Phase 1

- Multiple services or regions.
- Redis or a queue platform.
- An admin web console.
- Push notification infrastructure.
- Vector search or embeddings.
- Payment collection, merchant setup, or real checkout.
- Provider selection, credentials, or spend.

## 16. Open items affecting the backend

- The first production provider, model allowlist, evaluation-only access, spend cap, and data terms are OPEN-03 and are not resolved here.
- Retention, deletion, backups, and log retention are OPEN-05 and are designed as configurable, not fixed.
- Hosting provider, region, and budget are OPEN-06 and are not resolved here.
- The email provider is OPEN-07 and is left behind an interface.
- Exact Free plan entitlements are to be confirmed with the owner.
- Exact password hashing parameters and session lifetimes are server configuration, not invented as product law here.
