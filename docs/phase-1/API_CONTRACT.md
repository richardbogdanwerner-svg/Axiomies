# AXIOMIES — Phase 1 API Contract

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `ANDROID_ARCHITECTURE.md`, `BACKEND_ARCHITECTURE.md`, `AI_GATEWAY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `INFRASTRUCTURE_EVALUATION.md`, `ENGINEERING_STANDARDS.md`, `PRODUCT_REQUIREMENTS.md`, `MVP_SCOPE.md`, `USER_WORKFLOWS.md`

This document proposes the API contract for the AXIOMIES closed beta. It is written so the Android app, backend, and AI gateway agree on the same contract. It is not yet implemented. It does not create a live API, select a provider, or spend money.

The contract is the place where product workflows, gateway behavior, usage, limits, deletion, export, and error behavior become explicit and testable.

## 1. General principles

1. **Server authority.** Authentication, authorization, entitlements, usage, limits, and cost controls are enforced on the server.
2. **One versioned API.** The MVP uses `/v1` for the application API. The contract is versioned so the Android client has a stable expectation.
3. **JSON over HTTPS.** Request and response bodies are JSON. Streaming uses SSE where the contract calls for it.
4. **Explicit errors.** Errors use a stable problem-detail shape with a code, a localized message key where relevant, and a request id. Raw provider errors are not slapped directly onto the client.
5. **No fake success.** Streaming, jobs, uploads, usage, and deletion have explicit states.
6. **Link consistency.** Endpoint names, object names, and field names in this document match the other Phase 1 documents.

## 2. Base conventions

- Base path for application traffic: `/v1`.
- Health and readiness: `/healthz` and `/readyz` or equivalent non-versioned endpoints.
- Content type: `application/json` unless the endpoint is a stream.
- Auth header: `Authorization: Bearer <access_token>`.
- Pagination: cursor-based pagination for lists where the contract uses it.
- Idempotency: where the contract uses it, the client supplies an idempotency key or request identity and the server treats repeated safe requests consistently.
- Limits: the server may return 429 or equivalent for rate limits and spend-limit states, with actionable headers or message guidance.
- Localization: error and message text is localized when the contract uses localized messages; the client may request or reflect the user's language.

## 3. Authentication endpoints

These cover `ACC-01` to `ACC-04` and `ACC-02` session behavior.

### 3.1 Sign-up

- `POST /v1/auth/signup`
- Body: email, password, password confirmation, locale preference where provided.
- Server validates format and strength, stores the password as a slow hash, sends verification, and does not allow the first AI request before verification.
- Weak passwords are rejected with a specific reason (`ACC-01`).

### 3.2 Email verification

- `POST /v1/auth/verify-email`
- Body: verification token or code.
- Marks the account verified.
- Resend is rate-limited and shows a countdown in the app (`WF-01`).

### 3.3 Sign-in

- `POST /v1/auth/signin`
- Body: email, password.
- Returns access token and refresh token material for the client to store as specified in `ANDROID_ARCHITECTURE.md`.
- Expired sessions renew silently where possible (`ACC-02`).

### 3.4 Session renewal

- `POST /v1/auth/refresh`
- Body: refresh token.
- Returns a new access token and rotates the refresh token.
- Revoked or reused refresh tokens fail safely to sign-in (`ACC-02`).

### 3.5 Sign out

- `POST /v1/auth/signout`
- Revokes the current session family as appropriate.
- The app clears local tokens and cached private data (`WF-08`).

### 3.6 Password reset request

- `POST /v1/auth/password-reset/request`
- Body: email.
- Returns a generic response that does not reveal whether the account exists (`WF-01`).
- Sends a time-limited, single-use reset token or code (`ACC-03`).

### 3.7 Password reset confirm

- `POST /v1/auth/password-reset/confirm`
- Body: reset token or code, new password.
- Expired or reused tokens show a clear error (`ACC-03`).
- On success, relevant sessions are revoked.

## 4. Account and settings endpoints

These cover `ACC-04`, `PRIV-06`, `SET-01`, and `SET-02`.

### 4.1 Current account

- `GET /v1/account/me`
- Returns the authenticated user's email, plan, and other owned account details.
- Used by the app to show account and plan state.

### 4.2 Correct email

- `POST /v1/account/correct-email`
- Requires re-authentication and email verification for the new address (`PRIV-06`).
- Corrections to usage or billing records go through the documented support contact (`PRIV-06`).

### 4.3 Delete account

- `POST /v1/account/delete`
- Requires password re-entry and explicit confirmation (`ACC-04`, `SET-02`).
- On success, the account becomes inaccessible immediately and data is purged per the owner-approved retention model (`ACC-04`).
- On failure, nothing is partially deleted silently (`WF-08`).

### 4.4 Preferences

- `GET /v1/account/preferences`
- `PATCH /v1/account/preferences`
- Covers locale, theme, and provider notice acknowledgment where those belong server-side.

### 4.5 Provider data-processing notice acknowledgment

- The app records acknowledgment per `PRIV-04`.
- The server stores the acknowledgment state through `PATCH /v1/account/preferences` (section 4.4), so the user can review the notice again in Settings and so the first selected-content send can be gated.

## 5. Plan and usage endpoints

These cover `USE-01`, `USE-02`, `BILL-01`, `BILL-02`, `SET-01`.

### 5.1 Plan

- `GET /v1/plan`
- Returns the current plan and real plan details from the server (`BILL-01`, `BILL-02`).
- During beta, the Free plan is the only active plan; purchase controls are absent or clearly disabled (`BILL-01`).
- Client-supplied plan, balance, or credit values are ignored (`BILL-02`).

### 5.2 Usage

- `GET /v1/usage`
- Returns plan, period, reset time, requests used, input tokens, output tokens, and remaining allowance (`USE-01`).
- Values come from the server; refresh reflects settled usage (`USE-01`).
- If loading fails, the app shows an error with retry; it does not show guessed balances (`WF-07`).

### 5.3 Entitlement check

- Before AI actions, the server checks entitlements and limits.
- If a limit is reached, the AI action is blocked before sending with the reason and reset time (`USE-02`).
- The server rejects any bypass even if the app is modified (`USE-02`).

## 6. Document endpoints

These cover `DOC-01` to `DOC-05`.

### 6.1 Upload

- `POST /v1/documents`
- Multipart upload with size and type limits from the server.
- Type is verified from content, not only extension (`DOC-01`).
- Supported types: PDF with a text layer, TXT, Markdown (`PD-06`, `DOC-01`).
- Returns a document identifier and upload/processing status.

### 6.2 List documents

- `GET /v1/documents`
- Paginated list of the authenticated user's documents.

### 6.3 Get document

- `GET /v1/documents/{id}`
- Returns document metadata and processing status.
- Ready shows extracted character count and a short text preview (`DOC-02`).
- Failed states the reason and whether retry is possible (`DOC-02`).
- Markdown rendering is a client UI capability, not a server document endpoint (`CHAT-02`).

### 6.4 Delete document

- `DELETE /v1/documents/{id}`
- Deletes stored file, extracted text, and context links where required (`DOC-04`).
- Does not delete an existing study set; the study set shows the source as no longer available (`DOC-04`).
- Files are never publicly addressable (`DOC-05`).

### 6.5 Document preview and context

- The app can request document text preview or chunk selection for context where the contract supports it.
- Uses `GET /v1/documents/{id}` for the preview and `POST /v1/context/preview` for selected context chunks.
- Very long documents are chunked server-side; the user sees that only relevant sections are used when the document exceeds the input budget (`WF-04`).

## 7. Notes endpoints

These cover `NOTE-01`, `NOTE-02`.

### 7.1 List notes

- `GET /v1/notes`
- Optional filter by study set.

### 7.2 Create note

- `POST /v1/notes`
- Title and body; optional study-set link.

### 7.3 Update note

- `PATCH /v1/notes/{id}`
- Edits title and/or body.

### 7.4 Delete note

- `DELETE /v1/notes/{id}`
- Removes the note from context automatically (`WF-05`).
- Existing chats keep their message history and show the note as no longer available if referenced (`WF-05`).

## 8. Study workspace endpoints

These cover `STUDY-01` to `STUDY-07`.

### 8.1 Study sets

- `POST /v1/study-sets`
- `GET /v1/study-sets`
- `GET /v1/study-sets/{id}`
- `PATCH /v1/study-sets/{id}`
- `DELETE /v1/study-sets/{id}`
- Study set has title, subject, optional exam date and time, and attached ready documents or notes (`STUDY-01`).
- Exam date must be in the future (`STUDY-01`).
- Delete study set requires confirmation and keeps source documents and notes unless separately deleted (`STUDY-07`).

### 8.2 Sources

- `POST /v1/study-sets/{id}/sources`
- `DELETE /v1/study-sets/{id}/sources/{source_id}`
- Attach or remove ready documents or notes as sources.

### 8.3 Study brief generation

- `POST /v1/study-sets/{id}/brief/generate`
- Runs as a background job (`BACKEND_ARCHITECTURE.md`); returns a job identifier. The client polls `GET /v1/jobs/{job_id}` for status.
- Result: key concepts with short explanations and source references (`STUDY-02`).
- Content is saved and labeled AI-generated (`STUDY-02`).
- Regeneration replaces the brief and warns that edited content may be lost; it uses usage allowance (`WF-02`).
- If there is not enough source text, the server explains why and suggests adding material (`WF-02`).

### 8.4 Practice generation

- `POST /v1/study-sets/{id}/practice/generate`
- Runs as a background job (`BACKEND_ARCHITECTURE.md`); returns a job identifier. The client polls `GET /v1/jobs/{job_id}` for status.
- Result: practice questions with answers and explanations (`STUDY-03`).
- User reveals each answer, then marks "got it" or "review" (`STUDY-03`).
- No automatic grading of free-text answers (`PD-15`).
- Regeneration requires confirmation and uses usage allowance; previous questions remain intact on failure (`WF-03`).

### 8.5 Self-assessment update

- `PATCH /v1/practice/{id}/assessment`
- Sets "got it" or "review".

### 8.6 Study plan generation

- `POST /v1/study-sets/{id}/plan/generate`
- Requires an exam date and a brief or ready sources with a clear notice (`STUDY-04`).
- Runs as a background job (`BACKEND_ARCHITECTURE.md`); returns a job identifier. The client polls `GET /v1/jobs/{job_id}` for status.
- Result: sessions with date, topic, duration, and done state, spread before the exam date (`STUDY-04`).
- Regeneration requires confirmation and warns that manual edits will be replaced (`STUDY-04`).

### 8.7 Sessions

- `GET /v1/study-sets/{id}/sessions`
- `POST /v1/study-sets/{id}/sessions`
- `PATCH /v1/study-sets/{id}/sessions/{session_id}`
- `DELETE /v1/study-sets/{id}/sessions/{session_id}`
- User can add, edit, reschedule, and delete sessions (`STUDY-04`).
- Invalid dates are blocked with a reason (`WF-02`).
- Progress is completed sessions divided by total sessions; 0 of 0 is an empty state, not 100% (`STUDY-05`).

### 8.8 Study workspace list

- `GET /v1/study/workspace`
- Lists study sets with exam countdown, progress, and last activity (`STUDY-07`).

## 9. Conversation and chat endpoints

These cover `CHAT-01` to `CHAT-07`, `HIST-01` to `HIST-03`.

### 9.1 Conversations

- `GET /v1/conversations`
- `POST /v1/conversations`
- `GET /v1/conversations/{id}`
- `PATCH /v1/conversations/{id}`
- `DELETE /v1/conversations/{id}`
- List newest first with title, last activity, and preview (`HIST-01`).
- Empty list has a helpful empty state (`HIST-01`).
- New conversations get an automatic title from the first message; the user can rename or delete them (`HIST-02`).
- Delete requires confirmation and removes messages and context links (`HIST-02`).
- Opening a conversation restores its messages in order; failed or incomplete messages are visibly marked (`HIST-03`).

### 9.2 Models

- `GET /v1/models`
- Returns the models allowed by the user's server-side plan (`CHAT-03`).
- Each model includes provider, model name, plain-language speed/depth hint, and capability information.
- Default model is chosen per plan (`CHAT-03`).
- User can change model for a conversation; the choice persists (`CHAT-03`).

### 9.3 Context preview

- `POST /v1/context/preview`
- Given selected documents and notes, returns what would be sent and an approximate budget where available (`CHAT-04`, `CHAT-05`).
- Helps the app show selected context before send.

### 9.4 Send message

- `POST /v1/conversations/{id}/messages`
- Body: content, model key, selected context references, idempotency or request identity.
- Before the first send that includes selected content, the app shows the PRIV-04 notice in the user's language and continues only after acknowledgment (`PRIV-04`).
- Before send, the app shows selected context as removable chips (`CHAT-04`).
- If selected context exceeds the allowed input budget, the send is blocked with a clear message and a way to remove context; selected context is never silently truncated (`CHAT-05`).
- User message appears immediately; stream starts (`CHAT-01`).
- Stop produces a partial message saved with an "incomplete" label (`CHAT-01`).
- On completion, the answer is saved and the conversation title is set from the first message if not set (`CHAT-01`, `HIST-02`).
- Usage is settled server-side; the usage screen shows updated numbers after refresh (`USE-01`).

### 9.5 Streaming events

- Chat send returns an SSE stream where the contract uses streaming.
- Events include at least: start, text delta, completion, usage, and error.
- Provider errors are normalized into stable error events.
- Partial output is saved with explicit status when streaming ends early.

### 9.6 Retry

- A retry of the same user message is idempotent and does not duplicate the user message or double usage (`CHAT-06`).
- Retry is safe before any irreversible or billable outcome; after that, retry behavior is bounded and only for safe cases (`AI_GATEWAY_ARCHITECTURE.md`).

### 9.7 Chat errors

- Provider or network errors appear in the user's language with an actionable next step (`CHAT-06`).
- Retry, try later, or remove context as appropriate (`CHAT-06`).
- Raw provider errors are not shown unless useful (`CHAT-06`).
- Session expiry during streaming saves partial state, refreshes session, and lets the user retry; the message is not lost (`WF-03`).

## 10. Usage and cost endpoints

These cover `USE-01`, `USE-02`, `OPS-02`.

### 10.1 Usage refresh

- Already covered under section 5.2.
- After AI actions, the app refreshes usage from the server (`USE-01`).

### 10.2 Limit and cap behavior

- Per-user limits block AI actions before sending, with reason and reset time (`USE-02`).
- Global spend cap fails closed and returns a service-unavailable state with honest copy, not "you reached your limit" if the user did not (`OPS-02`).
- Study content remains readable when AI is blocked by a cap (`OPS-02`).
- Server configuration for limits is not exposed in the Android app (`OPS-02`).

## 11. Export endpoints

These cover `PRIV-05`.

### 11.1 Request export

- `POST /v1/account/export/request`
- Creates an asynchronous export job for the authenticated user (`PRIV-05`).
- Export includes conversations, saved notes, study sets, extracted document text, and usage records; original uploaded files are included when still retained (`PRIV-05`).

### 11.2 Export status

- `GET /v1/account/export/{job_id}`
- Returns progress or completion (`PRIV-05`).

### 11.3 Export download

- `GET /v1/account/export/{job_id}/download`
- Download is restricted to the authenticated user (`PRIV-05`).
- Common machine-readable format, for example JSON plus original files where still retained (`PRIV-05`).
- If export fails, the user sees an error and all data stays unchanged (`WF-08`).

## 12. Job and status endpoints

These support file processing, generation, and export.

### 12.1 Job status

- `GET /v1/jobs/{job_id}`
- Returns job status and, where relevant, result reference.
- Used for document processing and study brief, practice, and study plan generation.

### 12.2 Document processing status

- Covered by document endpoints in section 6 where the contract exposes status directly.
- Status values: queued, processing, ready, failed (`DOC-02`).

## 13. Health and observability endpoints

These cover `OPS-01`.

### 13.1 Health

- `/healthz` and `/readyz` or equivalent.
- Do not expose message content, documents, passwords, or tokens.

### 13.2 Correlation

- Every request has a correlation id used in structured logs (`OPS-01`).
- Logs do not contain message content, document content, passwords, or tokens (`OPS-01`).

## 14. Error contract

All error responses use a stable problem-detail shape.

Fields include:
- `code` — a stable application error code.
- `message` or `message_key` — localized human-readable text where relevant.
- `request_id` — correlation id for support and debugging.
- `details` — optional field-level or context details when useful.

Error behavior rules:
- Errors are localized when the contract uses localized messages.
- Retry is offered when safe.
- Limit and cap states explain the reason and next step.
- Raw provider errors are not returned to the client unless useful.
- Cross-user access returns 404, not a leak of existence.

## 15. Idempotency and safe retries

- Where the contract uses idempotency, the same request identity produces a consistent result for safe retries.
- Retrying a streamed chat message does not duplicate the user message or double usage.
- Retrying a generation job is safe and re-runnable.
- The server never charges usage or creates duplicate messages on a safe retry.

## 16. Content and privacy rules in the contract

- Files are never publicly addressable (`DOC-05`).
- Documents are sent to the AI provider only when selected (`DOC-05`).
- Only selected context is sent; unselected context is never sent (`CHAT-04`, `AI_GATEWAY_ARCHITECTURE.md`).
- Context preview shows selected content and approximate budget where available (`CHAT-05`).
- The first send that includes selected content triggers the provider data-processing notice in the user's language, and send continues only after acknowledgment (`PRIV-04`).

## 17. Versioning

- The MVP uses `/v1` for the application API.
- Changes are additive under `/v1` where possible.
- Breaking changes require a new version or an owner-approved migration path.
- Deprecation is documented and communicated through the contract, not silently.

## 18. Contract consistency checks

This contract is written to be consistent with the other Phase 1 documents. The following must agree:

- Object names: user, account, document, note, study set, session, conversation, message, usage, export, job, model.
- Ownership and 404 behavior for cross-user access.
- Deletion behavior: document, note, study set, conversation, account.
- Usage and limit behavior for Free plan only during beta.
- Streaming chat states: start, delta, stop, incomplete, complete, error.
- Provider notice behavior for the first selected-content send.
- Export behavior: async, authenticated, progress, download restricted to the user.

If a later reader finds a mismatch between this contract and another Phase 1 document, that is a defect to fix in the contract package, not a reason to pick one arbitrarily.

## 19. Non-goals for the API contract in Phase 1

- GraphQL or gRPC (REST + JSON + SSE is the proposed contract).
- Public file URLs.
- Provider-approved model behavior or pricing.
- Retention periods.
- Payment or checkout endpoints.
- Push notification infrastructure endpoints.
- Admin console endpoints.

## 20. Open items affecting the API contract

- The model allowlist and any per-plan defaults are OPEN-03.
- Retention, deletion, backups, and log retention are OPEN-05 and affect contract behavior around purge and retention only through configurable design.
- Hosting provider, region, and budget are OPEN-06 and do not change the contract, but they affect where it runs and how data protection is realized.
- Email provider is OPEN-07 and affects only server-side email sending behavior, not the API contract shape.
- Exact Free plan entitlements are to be confirmed with the owner.
