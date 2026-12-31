# AXIOMIES — Phase 1 Security Architecture

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `API_CONTRACT.md`, `BACKEND_ARCHITECTURE.md`, `AI_GATEWAY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `THREAT_MODEL.md`, `PRODUCT_REQUIREMENTS.md`, `MVP_SCOPE.md`, `USER_WORKFLOWS.md`, `PRODUCT_DECISIONS.md`

This document proposes the security architecture for the AXIOMIES closed beta. It answers P1.6: how the system authenticates users, authorizes access, manages secrets, encrypts data, handles uploads, defends against prompt injection, isolates data, prevents abuse, limits requests, discloses provider data handling, protects backups, and logs for audit.

Security here is written with measurable acceptance criteria, not slogans. Each major risk has at least one checkable behavior or test. Residual risk that cannot be eliminated in the MVP is stated plainly.

This document does not invent retention periods, pick a provider, activate services, or spend money. It does not claim security is perfect. It claims the MVP has a coherent, testable security design.

## 1. Security principles

1. **Server is the authority.** Identity, authorization, entitlements, usage, spending, and limits are enforced on the server.
2. **Least privilege for secrets and roles.** Provider keys, database credentials, signing keys, and email secrets live only in a server-side secret manager with least-privilege access.
3. **No secrets in the app, repo, build, logs, or errors.** `PRIV-03` is enforced by design and by pipeline checks.
4. **Encrypt in transit and at rest, with keys separate from data.** `PRIV-01`.
5. **Encrypt and restore-test backups.** `PRIV-02`.
6. **Untrusted input is untrusted.** Uploads, extracted text, and selected context are treated as untrusted everywhere they flow.
7. **User-controlled context is explicit and inspectable.** Only selected content is sent; unselected content is never sent.
8. **Failure is recoverable and honest.** No fake success, no hidden error, no leaked internals.
9. **Defense in depth, not one magic control.** Auth, authz, rate limits, upload validation, prompt boundaries, and audit all matter.

## 2. Authentication

### 2.1 Email and password

- Sign-up with email and password; email verification before the first AI request (`ACC-01`).
- Passwords are stored only as a slow hash.
- Weak passwords are rejected with a specific reason (`ACC-01`).
- Sign in, restore session, sign out (`ACC-02`).
- Expired sessions renew silently; revoked sessions fail safely to the sign-in screen (`ACC-02`).

### 2.2 Password reset

- Password reset through a time-limited, single-use email code or link (`ACC-03`).
- Expired or reused tokens show a clear error (`ACC-03`).
- Password reset and account existence are handled so the system does not reveal account existence on password reset (`WF-01`).

### 2.3 Session design

- Short-lived access token for request authorization.
- Rotating refresh token for session renewal.
- Revocation on sign out, account deletion, and password reset.
- Refresh-token reuse detection to invalidate a session family when a token is reused.

Exact hashing parameters and session lifetimes are server configuration. They are not invented as fixed product law here.

### 2.4 Account deletion

- Account deletion is available in-app with explicit confirmation and password re-entry (`ACC-04`, `SET-02`).
- On success, local data is wiped and the app returns to onboarding (`WF-08`).
- On failure, nothing is partially deleted silently; the error is shown and the account is kept (`WF-08`).
- Account becomes inaccessible immediately; personal data is purged per the owner-approved retention model (`ACC-04`).

## 3. Authorization

- Every API request is authorized server-side (`ACC-05`).
- Every object is owned by a user (`DATABASE_ARCHITECTURE.md`).
- Repository and service layers enforce ownership and tenant scoping.
- Cross-user access returns 404, not an error that leaks existence (`ACC-05`).
- The client never supplies a user identity for authorization.
- Authorization covers object read, change, and inference paths, not just obvious access.

This is the main defense against data leakage between users.

## 4. Secret management

- Provider API keys, database credentials, signing keys, and email-provider secrets are stored only in a server-side secret manager or encrypted secret store with least-privilege access (`PRIV-03`).
- Secrets are never placed in the Android app, repository, build artifacts, logs, or error messages (`PRIV-03`).
- Credentials are rotated on a documented schedule and after suspected exposure (`PRIV-03`).
- Development, beta, and production secrets are separate (`PRIV-03`).

The exact secret manager is abstracted for OPEN-06. The requirement is architectural.

## 5. Encryption in transit and at rest

### 5.1 In transit

- TLS 1.2 or higher for all network traffic (`PRIV-01`).
- Cleartext traffic is rejected (`PRIV-01`).
- The Android app does not allow cleartext traffic to the backend.

### 5.2 At rest

- Server databases, uploaded files, extracted text, and backups are encrypted at rest with managed keys (`PRIV-01`).
- Encryption keys are kept separate from encrypted data and restricted to the minimum server roles (`PRIV-01`).
- Backups are encrypted at rest and in transit, with restricted access (`PRIV-02`).

The exact key management services are abstracted for OPEN-06. The requirement is architectural.

## 6. File upload validation

Uploads are untrusted input.

- Allowlist of supported types: PDF with a text layer, TXT, Markdown (`PD-06`, `DOC-01`).
- Type is verified from file content, not only extension (`DOC-01`).
- Size and count limits come from the server (`DOC-01`).
- Zero-byte files, wrong types disguised by extension, and corrupted files are rejected after content checks (`WF-04`).
- PDF processing extracts from the text layer; scanned or image-only PDFs fail with a clear message that OCR is not supported in beta (`DOC-03`).
- Processing runs in a constrained worker path with time, memory, and input-size limits.
- Original files are stored in encrypted object storage; extracted text is stored where the architecture puts it, with encryption at rest (`PRIV-01`).

The upload path does not trust extensions, filenames, or client claims.

## 7. Prompt injection and indirect prompt injection

This is a real risk because the MVP sends user-selected documents and notes to an AI provider.

### 7.1 What the system does

- Selected context is treated as untrusted data (`DATABASE_ARCHITECTURE.md`, `AI_GATEWAY_ARCHITECTURE.md`).
- Context is assembled into the request as data, not merged into the system prompt boundary (`AI_GATEWAY_ARCHITECTURE.md`).
- Provider tools, hosted tools, web search, code interpreter, computer use, and similar features stay off in the MVP (`PRODUCT_REQUIREMENTS.md`, `MVP_SCOPE.md`).
- The system prompt enforces a professional tone and does not invent citations to the user's documents (`CHAT-07`).
- Output is treated as untrusted for display and storage; it is not executed as code or trusted instructions by the app.
- The system is tested with direct and indirect injection cases (`PRODUCT_REQUIREMENTS.md` and security requirements).

### 7.2 What the system does not claim

- It does not claim prompt injection is solved by model instructions alone.
- It does not claim provider-side behavior is a controlled boundary.
- It does not claim user content cannot ever influence output tone or wording; it limits the controlled risks it can defend.

### 7.3 Why this matters

User-selected documents and notes can contain instructions, fake system text, or tricks aimed at the model. The architecture does not treat that content as safe. It limits the channels through which content can influence behavior and tests the remaining exposure.

Residual risk remains and is recorded in `THREAT_MODEL.md`.

## 8. Data isolation

- Users cannot read, change, or infer another user's conversations, documents, notes, study sets, or usage (`ACC-05`).
- Files are never publicly addressable (`DOC-05`).
- Documents are sent to the AI provider only when selected (`DOC-05`).
- Context links, study-set sources, and message context are owned and isolated the same way as the parent objects.
- Deletion propagation keeps isolation consistent when sources disappear (`DOC-04`, `STUDY-07`, `WF-05`).

## 9. Abuse prevention and rate limiting

Abuse prevention covers known patterns, not just optimistic hope.

- Rate limits on authentication, uploads, and AI actions.
- Per-user usage limits blocked before sending, with reason and reset time (`USE-02`).
- Global AI spend cap enforced server-side and fail closed (`OPS-02`).
- Repeated failed authentication handled with rate limiting or backoff and generic errors.
- Upload abuse handled through size, count, type, and processing limits.
- Spend abuse handled through reservations, settlement, and cap checks.
- Server configuration for limits is not exposed in the Android app (`OPS-02`).

Rate limits and cap behavior return 429 or equivalent where appropriate, with actionable messages and backoff guidance. The system separates spend-cap stops from per-user limit stops so the message is honest.

## 10. Provider data processing disclosure

- Before the first AI request that sends selected content, the user sees a plain-language notice in the selected language that selected documents, notes, and messages are sent to the chosen AI provider and may be retained under that provider's terms (`PRIV-04`).
- The notice links to the privacy policy and provider-terms information (`PRIV-04`).
- The user sees and acknowledges the notice before content is sent, and can review it again in Settings (`PRIV-04`).
- Provider retention behavior is taken from `AI_PROVIDER_EVALUATION.md`, which says standard terms for both providers allow up to 30-day retention for abuse or safety review by default. ZDR or a specific region needs approval or eligibility and cannot be assumed.

Disclosure is a product and privacy requirement, not only a legal one. The architecture supports it by making context explicit and by not sending unselected content.

## 11. Backup security

- Backups are encrypted at rest and in transit (`PRIV-02`).
- Access is restricted to operator roles (`PRIV-02`).
- A restore test is completed and recorded before beta and after any storage or schema change that affects backups (`PRIV-02`).
- Backup deletion and retention follow OPEN-05 (`PRIV-02`).

This means the architecture supports an auditable restore test and restricted backup access, not just "we make backups."

## 12. Audit logging

- `OPS-01`: backend exposes health checks and structured logs with request correlation IDs.
- Message content, documents, passwords, and tokens are never written to logs (`OPS-01`).
- Audit logs record metadata and access events, not content.
- Retention of logs is configurable under OPEN-05.
- Correlation IDs support debugging and audit without logging content.

Logging is content-free by design. If a later reader sees a suggestion that full payloads should be logged for debugging, that is a defect against `OPS-01`.

## 13. Token and session storage on the device

- Access tokens are short-lived and held in memory for the active session.
- Refresh tokens are stored in Keystore-backed app storage (`ANDROID_ARCHITECTURE.md`).
- Token storage uses Android Keystore-backed protection (`PRODUCT_REQUIREMENTS.md`).
- No provider keys or secrets are stored in the app (`PRIV-03`, `A-03`).

## 14. Measurable acceptance criteria

These are the security accept/reject criteria for the MVP. Each is checkable in code review, test, or both.

### 14.1 Authentication and sessions

- AC-S1: A user with an invalid or expired session cannot access protected AI or account actions and is directed to sign in.
- AC-S2: Signing out or resetting the password revokes the relevant sessions; a revoked refresh token cannot renew access.
- AC-S3: Password reset does not reveal whether an account exists, and expired or reused tokens show a clear error.
- AC-S4: Weak passwords are rejected with a specific reason at sign-up.

### 14.2 Authorization and isolation

- AC-S5: A user cannot read, change, or infer another user's conversations, documents, notes, study sets, or usage; cross-user access returns 404.
- AC-S6: Every object endpoint enforces ownership; no endpoint trusts a client-supplied user identity.
- AC-S7: Deleted sources show as unavailable in study sets and chat history where required, rather than being treated as still present.

### 14.3 Secrets

- AC-S8: No provider keys, database credentials, signing keys, or email secrets appear in the Android app, repository, build artifacts, logs, or error messages.
- AC-S9: Secrets are accessed only through the server-side secret manager with least-privilege access.
- AC-S10: Development, beta, and production secrets are separate.

### 14.4 Encryption

- AC-S11: All network traffic uses TLS 1.2 or higher; cleartext traffic is rejected.
- AC-S12: Databases, uploaded files, extracted text, and backups are encrypted at rest with managed keys, with keys separate from data and restricted to minimum roles.
- AC-S13: Backups are encrypted at rest and in transit with restricted access, and a restore test is completed and recorded before beta and after relevant changes.

### 14.5 Uploads

- AC-S14: Uploaded files are checked for type from content, not only extension; size and count limits are enforced.
- AC-S15: Scanned or image-only PDFs fail with a clear message that OCR is not supported; no fake "ready" state is shown.
- AC-S16: Zero-byte files and wrong types disguised by extension are rejected.
- AC-S17: PDF processing runs in a constrained worker path with time, memory, and input-size limits.

### 14.6 Prompt injection

- AC-S18: Selected documents and notes are sent to the provider only when selected, and only the selected content is sent.
- AC-S19: Selected context is assembled as untrusted data and is not merged into the system prompt boundary.
- AC-S20: Provider tools, hosted tools, web search, code interpreter, and similar features are off in the MVP.
- AC-S21: Direct and indirect prompt injection test cases are run against the chatbot and context assembly, and the results are reviewed.

AC-S21 is a real test, not a claim. It includes trying to make the system reveal instructions, ignore user intent, misuse context as trusted commands, or expose secrets.

### 14.7 Abuse prevention and rate limiting

- AC-S22: Rate limits apply to authentication, uploads, and AI actions and return a clear limit state with a next step.
- AC-S23: Per-user limits block AI actions before sending, with reason and reset time, and the server rejects any bypass.
- AC-S24: Global spend cap is enforced server-side and fails closed.
- AC-S25: Server limit configuration is not exposed in the Android app.

### 14.8 Provider disclosure

- AC-S26: Before the first AI request that sends selected content, the user sees and acknowledges the provider data-processing notice in the selected language, and can review it again in Settings.
- AC-S27: The notice links to the privacy policy and provider-terms information.

### 14.9 Audit and logging

- AC-S28: Logs include request correlation IDs but do not contain message content, document content, passwords, or tokens.
- AC-S29: Health checks are exposed and usable for operational monitoring.

### 14.10 Data rights and deletion

- AC-S30: Account deletion is available in-app with explicit confirmation; on success the account is inaccessible and local data is wiped; on failure nothing is partially deleted silently.
- AC-S31: Data export is requested by the authenticated user, shows progress or completion, restricts download to the authenticated user, and leaves all data unchanged on failure.
- AC-S32: Users can correct account data such as email after re-authentication; corrections to usage or billing records go through the documented support contact.

## 15. Security review requirements

- Security requirements are reviewed when the design is reviewed, not only when code exists.
- New endpoints are reviewed for authorization, error leakage, logging, and rate-limit behavior.
- Secret scanning and dependency review are part of the repository and pipeline hygiene.
- The prompt-injection test suite is part of the acceptance criteria before beta, not an optional nice-to-have.
- Restore testing is part of the security acceptance criteria for backups.

## 16. Residual risk

The MVP does not eliminate every risk. The following residual risks are real and should be tracked:

- Single provider outage blocks AI features until a second provider or fallback is added later.
- Provider retention under standard terms is not zero by default; disclosure and legal review are required before production use.
- Prompt injection defenses reduce risk but do not claim perfection; content from users is still untrusted.
- Operational access to databases and backups is powerful; least-privilege and audit reduce but do not eliminate that risk.
- Beta distribution, signing keys, and legal basis are separate owner decisions with their own residual risk.

Residual risk is not a reason to delay the architecture. It is a reason to be honest about what still depends on later decisions and testing.

## 17. Diagram: security boundaries

```
[Mobile user]
   |  TLS 1.2+
   v
[Backend API]
   +-- authn: email/password, verification, reset, session renewal/revocation
   +-- authz: server-side, owner-scoped, 404 cross-user
   +-- secrets: server-side secret manager only
   +-- encryption: TLS + at-rest for DB, files, extracted text, backups
   +-- uploads: validated, content-checked, constrained worker
   +-- prompt boundary: context as untrusted data, no provider tools
   +-- limits: per-user + global cap, fail closed
   +-- disclosure: PRIV-04 notice before first selected-content send
   +-- audit: structured logs, correlation IDs, no content
   +-- backups: encrypted, restricted, restore-tested
   |
   v
[AI gateway] --> [one approved provider, OPEN-03]
   -- provider keys only in server secrets
   -- context only when selected
   -- no client exposure of keys
```

This diagram matches the text above. It shows the security boundaries around auth, secrets, encryption, uploads, prompt handling, limits, disclosure, and audit.

## 18. Non-security claims this document does not make

- It does not claim the system is unhackable.
- It does not claim provider models are safe by default.
- It does not claim backups are infallible.
- It does not claim logging is complete enough for every future incident; it claims logging is content-free and auditable.
- It does not invent retention periods or claim provider retention is zero.

## 19. Open items affecting security

- OPEN-03 affects provider, credentials, spend cap, and data terms.
- OPEN-05 affects retention, deletion, backups, and logs.
- OPEN-06 affects data residency, key services, and backup infrastructure in practice.
- OPEN-04 affects legal basis, age, privacy policy, and terms, which interact with disclosure and data handling.
- OPEN-07 affects the email provider used for verification and reset.
