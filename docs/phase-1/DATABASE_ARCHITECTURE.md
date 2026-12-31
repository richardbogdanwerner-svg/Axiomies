# AXIOMIES — Phase 1 Database and Data Lifecycle Architecture

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `API_CONTRACT.md`, `BACKEND_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `ANDROID_ARCHITECTURE.md`, `PRODUCT_REQUIREMENTS.md`, `MVP_SCOPE.md`, `USER_WORKFLOWS.md`, `PRODUCT_DECISIONS.md`

This document proposes the database and data lifecycle architecture for the AXIOMIES closed beta. It answers P1.5: what data is stored, how it is owned and protected, how deletion propagates, how retention boundaries are handled, how export works, and how migrations are managed.

The data model is one PostgreSQL database for the MVP. Files and other large artifacts are stored in encrypted object storage. Everything that must be encrypted at rest is covered by `PRIV-01`. Retention, deletion timelines, and log retention are designed as configurable because they are owner decisions under OPEN-05.

This document does not invent retention periods. It describes what must be configurable and what must propagate when something is deleted.

## 1. Goals for the data layer

1. **Clear ownership.** Every user-owned object is owned, queryable by owner, and isolated from other users.
2. **Consistency.** Related objects stay consistent under creation, update, and deletion.
3. **Deletion that can be audited and propagated.** Deleting a conversation, document, note, study set, or account removes the right things live and leaves a clear purge path for the rest.
4. **Encryption and backup protection.** Databases, files, extracted text, and backups are encrypted at rest and protected by managed keys.
5. **Exportability.** Users can export their data in a common machine-readable format, with progress and authenticated download.
6. **Migrations that are reproducible.** Schema changes are versioned and applied as part of deployment.

## 2. Storage model overview

| Kind of data | Where it lives | Encryption |
| --- | --- | --- |
| Users, sessions, tokens metadata, jobs, usage, preferences, study sets, sessions, context links, notes, conversations, messages, extraction metadata | PostgreSQL | At rest via database encryption / managed keys (`PRIV-01`) |
| Uploaded files | Encrypted object storage | At rest and in transit (`PRIV-01`, `PRIV-02`) |
| Extracted document text and other large text artifacts | Where the architecture places them, with encryption at rest | At rest (`PRIV-01`) |
| Backups | Encrypted backups, restricted access | At rest and in transit (`PRIV-01`, `PRIV-02`) |
| Secrets | Server-side secret manager | Separate from data (`PRIV-03`) |

This is a relational core plus object storage for heavy artifacts. It avoids storing large binaries in the database while keeping structured relational data, references, and lifecycle in PostgreSQL.

## 3. Core entities

The following entities cover the MVP workflows. Exact column sets and constraints are implementation detail, but the entity meaning and ownership are architectural.

### 3.1 Users and identity

- **users** — user account, email, hashed password, verification state, locale, theme preference, account status, creation timestamps.
- **auth_sessions** — session metadata for renewal, revocation, and reuse detection. Refresh-token material is stored hashed; plaintext tokens are not stored.
- **email_tokens** — single-use, time-limited tokens for verification and password reset.

### 3.2 Documents

- **documents** — uploaded file metadata: owner, original name, type, size, content hash, storage reference, processing status, failure reason if any, timestamps.
- **document_extraction** — extracted text metadata: document reference, chunk index or section reference, character counts, storage reference for extracted text, timestamps.

Documents are owned by the user. Files are never publicly addressable. They are sent to the AI provider only when selected (`DOC-05`).

### 3.3 Notes

- **notes** — saved notes with title, body, owner, optional study-set link, timestamps.
- Notes can be attached as chat context (`NOTE-02`).
- Notes are editable and deletable.

### 3.4 Study workspace

- **study_sets** — title, subject, optional exam date and time, owner, timestamps.
- **study_set_sources** — links from a study set to ready documents or notes, so the set knows what sources it used.
- **study_briefs** — generated brief content, AI-generated labeling, source references, study-set link, timestamps, version tracking where the design requires it.
- **practice_content** — generated practice questions, answers, explanations, self-assessment state, study-set link, timestamps.
- **study_plan_sessions** — sessions with date, topic, duration, done status, study-set link, timestamps, and ordering.
- **progress** — computed as completed sessions divided by total sessions for a study set (`STUDY-05`). 0 of 0 is an empty state, not 100%.

### 3.5 Conversations and messages

- **conversations** — title, owner, model choice for the conversation, timestamps, last-activity tracking.
- **messages** — role, content, status, conversation link, owner, idempotency or request identity where used, timestamps.
- **message_context** — which documents or notes were included in a message, with source type, source reference, and availability handling when the source is later deleted.

### 3.6 Usage and entitlements

- **usage_records** — requests used, input tokens, output tokens, period boundaries, owner.
- **usage_reservations / usage_ledger** — reservation and settlement model so usage is honest and retries do not double-count where the design requires it.
- **provider_attempts** — provider-side cost tracking separate from user allowance, so the system can tell a spend-cap stop from a per-user limit.

### 3.7 Preferences and settings

- **user_preferences** — locale, theme, provider notice acknowledgment, and other user settings that belong server-side.

### 3.8 Jobs and export

- **jobs** — job type, owner, status, attempts, lock state, error code, timestamps.
- **exports** — export job state, progress, completion, download reference restricted to the authenticated user.

## 4. Ownership and access control

- Every user-owned table carries ownership.
- Authorization is enforced at the service and repository layer.
- Queries are scoped by owner.
- Cross-user access returns 404 (`ACC-05`).
- The client never supplies a user identity for authorization.

This model makes ownership tests and audits easier and supports the "source unavailable" behavior when a source document or note is deleted but a study set or conversation still references it.

## 5. Context and source availability

Context links use source references, not just inline copies, so deletion can be tracked.

- When a document or note is deleted, live context links are removed where required.
- Where a study set or conversation still references a deleted source, the system shows "source unavailable" instead of pretending the source still exists (`DOC-04` behavior for study sets, message history behavior for chats).
- Existing chats keep their message history and show the note as no longer available if referenced (`WF-05`).

This is a first-class part of the data model, not an afterthought.

## 6. Encryption at rest

- Databases, uploaded files, extracted text, and backups are encrypted at rest with managed keys (`PRIV-01`).
- Encryption keys are separate from encrypted data and restricted to the minimum server roles (`PRIV-01`).
- Object storage encryption is part of the same requirements.
- Backups are encrypted at rest and in transit, with restricted access (`PRIV-02`).

The exact key management service is abstracted for OPEN-06. The requirement is architectural.

## 7. Backup protection

- Backups are encrypted at rest and in transit.
- Access is restricted to operator roles.
- A restore test is completed and recorded before beta and after any storage or schema change that affects backups (`PRIV-02`).
- Backup deletion and retention follow OPEN-05.

This means the architecture must support a repeatable restore test, not just "we have backups."

## 8. Deletion and data lifecycle

Deletion is designed as immediate access revocation plus a purge path plus propagation through owned references.

### 8.1 What happens live

- Account becomes inaccessible immediately after deletion with explicit confirmation (`ACC-04`).
- Deleting a document removes stored file, extracted text, and context links where required (`DOC-04`).
- Deleting a study set keeps source documents and notes unless separately deleted (`STUDY-07`).
- Deleting a conversation removes messages and context links (`HIST-02`).
- Deleting a note removes it from context automatically (`WF-05`).

### 8.2 What must be propagated

- Live data is removed or made inaccessible immediately where the product requires it.
- Backups and some storage systems may need a separate purge path.
- Retention timing for purge and backups is configurable under OPEN-05. This document does not set that timing.

### 8.3 What is not invented here

- Retention periods.
- Exact deletion timelines for backups, logs, or any other store.
- Assumptions about provider retention beyond what the provider evaluation says.

The architecture records the deletion paths that must exist and the owner decision that must later fix the timing.

## 9. Retention boundaries

Because OPEN-05 is unresolved, retention boundaries are designed as configurable.

This means:

- The system supports configurable retention for logs and operational data where that data exists.
- The system supports configurable purge timing for data that is deleted live but not yet purged from every store.
- The system does not present a specific day count as if it were approved.

If a reader sees a fixed retention number in this document, that is a defect. The architecture says what must be configurable, not what the numbers are.

Provider retention is taken from `AI_PROVIDER_EVALUATION.md` and disclosed to users through `PRIV-04`. It is not changed by the database design.

## 10. Data export

- Export is requested by the authenticated user (`PRIV-05`).
- Export is an asynchronous job because an account can be large.
- The user sees progress or completion.
- The download is restricted to the authenticated user.
- The export is a common machine-readable format, for example JSON plus original files where still retained.
- Export includes conversations, saved notes, study sets, extracted document text, and usage records. Original uploaded files are included when still retained.
- If export fails, the user sees an error and all data stays unchanged.

## 11. Data correction

- Users can correct account details the app stores, such as email address, in Settings after re-authentication (`PRIV-06`).
- Corrections to usage or billing records go through the documented support contact (`PRIV-06`).
- The data model supports correction flows without exposing other users' data.

## 12. Migrations

- Schema changes are applied with a versioned migration tool.
- Migrations are part of deployment, not manual edits.
- Migration history is reproducible.
- Backup and restore testing is tied to storage or schema changes that affect backups (`PRIV-02`).

## 13. Jobs and lifecycle state

Jobs use the same database as the rest of the system for the MVP. The job table supports:

- owner, type, status
- attempts and lock state for worker claiming
- error code where relevant
- timestamps

This supports document processing, study brief, practice, plan, and export jobs without a separate queue platform.

## 14. Diagram: data lifecycle

```
[User action]
   |
   v
[Backend services]
   +-- create / update / select (owner-scoped)
   +-- AI gateway (selected context only)
   +-- background jobs (processing, generation, export)
   |
   v
[PostgreSQL]  [encrypted object storage]
   |                |
   +-- owned data   +-- files, extracted text, exports, backups
   |
   v
[Deletion path]
   +-- live revocation / removal
   +-- context link propagation
   +-- purge path for backups / delayed stores (OPEN-05 timing)
   |
   v
[Export path]
   +-- async job
   +-- authenticated download
   +-- JSON + files where retained
```

This diagram matches the text above. It shows creation, AI use, jobs, deletion propagation, and export as one lifecycle, not separate unrelated systems.

## 15. Non-goals for the data layer in Phase 1

- Multiple databases per domain.
- Vector search or embeddings.
- Publicly addressable files.
- A fixed retention period.
- Provider-side retention control beyond disclosure.
- Payment or billing ledger beyond usage tracking for the Free plan.

## 16. Open items affecting the data layer

- Retention, deletion timelines, and log retention are OPEN-05.
- Hosting provider, region, and budget are OPEN-06 and affect data residency, backups, and secret storage choices in practice, but are not resolved here.
- The first provider and provider retention behavior come from OPEN-03 and `AI_PROVIDER_EVALUATION.md`.
- Exact Free plan entitlements are to be confirmed with the owner.
- Email provider is OPEN-07 and affects only server-side email sending, not the data model itself.
