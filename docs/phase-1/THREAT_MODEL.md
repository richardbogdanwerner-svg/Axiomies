# AXIOMIES — Phase 1 Threat Model

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `SECURITY_ARCHITECTURE.md`, `BACKEND_ARCHITECTURE.md`, `AI_GATEWAY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `API_CONTRACT.md`, `ANDROID_ARCHITECTURE.md`, `PRODUCT_REQUIREMENTS.md`, `MVP_SCOPE.md`

This document is the threat model for the AXIOMIES closed beta. It complements `SECURITY_ARCHITECTURE.md` by organizing the risks, trust boundaries, assets, actors, mitigations, and measurable acceptance criteria. It does not invent retention periods, pick a provider, activate services, or spend money.

The threat model is meant to be useful before code exists, because several risks shape the architecture. It is also meant to stay useful after code exists, because the same risks should be tested.

## 1. Approach

The threat model uses a simple structure:

- **Assets.** What we are protecting.
- **Actors.** Who or what interacts with the system, including attackers.
- **Trust boundaries.** Where trust changes.
- **Threats.** What could go wrong, organized so the mitigations in `SECURITY_ARCHITECTURE.md` can be checked against them.
- **Residual risk.** What remains after mitigation.

This is not a claim that all risk is eliminated. It is a claim that the major risks are identified and addressed in a way the team can test and review.

## 2. Assets

- User accounts and credentials.
- Sessions and refresh tokens.
- Conversations, messages, and context links.
- Documents, extracted text, and document metadata.
- Notes.
- Study sets, briefs, practice content, plans, and sessions.
- Usage records and usage reservations.
- Exports.
- Provider API keys, database credentials, signing keys, and email secrets.
- Backups.

## 3. Actors

- **Legitimate user.** A student using the app as intended.
- **Attacker with a valid account.** A user who has signed up and is trying to abuse the system or reach another user's data.
- **Attacker without an account.** An unauthenticated actor trying to access endpoints, abuse uploads, brute-force accounts, or cause cost.
- **Compromised client.** A modified Android app or device trying to bypass client-side limits or extract tokens.
- **Provider.** The AI provider, which receives selected context under the provider's terms.
- **Operator.** A person or role with backend and database access for operations.
- **Dependent services.** Email provider, object storage, secret manager, and similar services once chosen.

## 4. Trust boundaries

1. **Device to backend.** Only TLS-protected traffic is trusted. The client is not authoritative for identity, usage, limits, or content.
2. **Backend to provider.** The gateway is the only backend component that talks to the provider. Provider keys are server-side only.
3. **User to user.** Each user is isolated. Cross-user access must fail safely.
4. **Trusted application code to untrusted input.** Uploads, extracted text, and selected context are untrusted.
5. **Operator to data.** Operator access is powerful and must be least-privilege, audited, and restricted.
6. **Live data to backups.** Backups must be encrypted, restricted, and restore-tested.

## 5. Threats and mitigations

### 5.1 Account and session threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Credential stuffing or brute force | Attacker tries many passwords or codes | Slow password hash, rate limits, generic errors, email verification before first AI request | `AC-S1`, `AC-S3`, `AC-S4` |
| Session theft | Access or refresh token stolen from device or traffic | TLS, short-lived access token, Keystore-backed refresh token storage, revocation, reuse detection | `AC-S1`, `AC-S2`, device token storage in `ANDROID_ARCHITECTURE.md` |
| Session reuse after revoke | Revoked token family still works | Revocation on sign out, account deletion, password reset; reuse detection | `AC-S2` |
| Password reset account enumeration | System reveals whether an account exists | Generic password-reset responses, clear expired/reused token errors | `AC-S3`, `WF-01` |

### 5.2 Data isolation threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Cross-user data access | One user reads or infers another user's data | Owner-scoped queries, 404 behavior, server-side authz on every request, no client-supplied identity | `AC-S5`, `AC-S6` |
| Inference from error messages | Error wording leaks existence or structure | 404 for cross-user access, generic limit and reset messages where appropriate | `AC-S5`, `USE-02`, `OPS-02` |
| Source availability confusion | Deleted source treated as still present | Context links and source-availability handling in study sets and chat history | `AC-S7`, `DOC-04`, `STUDY-07`, `WF-05` |

### 5.3 Secret threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Secrets in the app, repo, build, logs, or errors | Provider keys, DB credentials, signing keys, or email secrets exposed | Server-side secret manager only, least-privilege access, no secrets in app/repo/build/logs/errors, rotation, separation of environments | `AC-S8`, `AC-S9`, `AC-S10` |
| Secret exfiltration through logging or errors | Sensitive data written to logs | Content-free logging, correlation ids only | `AC-S8`, `AC-S28` |

### 5.4 Encryption threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Cleartext network traffic | Traffic intercepted or downgraded | TLS 1.2+, reject cleartext, Android network security config | `AC-S11` |
| Unencrypted data at rest | Database, files, extracted text, or backups exposed if storage is accessed | Encryption at rest with managed keys, keys separate from data, minimum roles | `AC-S12` |
| Backup exposure or untested backups | Backups readable by wrong role or useless when needed | Encrypted backups, restricted access, restore test before beta and after relevant changes | `AC-S13` |

### 5.5 Upload and file threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Malicious or disguised file | Wrong type, zero-byte, corrupted, or unsafe content | Type check from content, size/count limits, constrained worker processing, no trust of extension or filename | `AC-S14`, `AC-S16` |
| Unsafe PDF handling | PDF features misused beyond text extraction | Extract text layer only, constrained processing, time/memory/input limits | `AC-S17` |
| Fake "ready" state for scans | User misled about OCR support | Scanned or image-only PDFs fail with a clear message; no fake ready state | `AC-S15`, `DOC-03` |
| Public file access | Uploaded file reachable without authorization | Files never publicly addressable | `AC-S14`, `DOC-05` |

### 5.6 Prompt injection and indirect injection threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Instruction in user content | Document or note text tries to change model behavior | Context treated as untrusted data, not merged into system prompt boundary, provider tools off in MVP, output treated as untrusted for display/storage | `AC-S18`, `AC-S19`, `AC-S20` |
| Secret exposure through model output | Model leaks instructions or system content | System prompt enforcement, tests for direct and indirect injection, residual risk tracked | `AC-S21` |
| Fake citations or invented sources | Model invents references to user documents | System prompt does not invent citations, source references come from extraction, output treated as untrusted | `CHAT-07`, `STUDY-02` |
| Tool abuse | Provider tools used to reach outside the intended scope | Hosted tools, web search, code interpreter, computer use, and similar features off in MVP | `AC-S20` |

### 5.7 Abuse, rate, and cost threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Limit bypass via modified app | Client-side limits evaded | Server-side entitlement and limit enforcement, server rejects bypass | `AC-S23`, `USE-02` |
| Runaway spend | Repeated or automated AI use exceeds budget | Usage reservations, settlement, per-user limits, global spend cap fail closed | `AC-S24`, `OPS-02` |
| Rate abuse | Flooding auth, uploads, or AI endpoints | Rate limits, actionable limit states, backoff guidance | `AC-S22` |
| Spend-cap confusion | User blamed for a cap they did not cause | Separate spend-cap stop from per-user limit stop, honest copy | `AC-S25`, `OPS-02` |
| Server config exposed to app | Limits or spending config leaked to client | Server configuration not exposed in Android app | `AC-S25`, `OPS-02` |

### 5.8 Provider and disclosure threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Undisclosed provider data processing | User sends content without understanding provider retention | First selected-content send gated by plain-language notice in user's language, link to privacy policy and provider terms, reviewable in Settings | `AC-S26`, `AC-S27`, `PRIV-04` |
| Provider retention misunderstood | Product implies zero retention when standard terms allow short retention | Disclosure based on provider evaluation; ZDR or region needs confirmed with provider before launch | `AC-S26`, `AI_PROVIDER_EVALUATION.md` |
| Provider outage or rate limit | AI features blocked by provider | Provider-independent gateway, single provider at launch understood as a risk, honest outage states | Residual risk in section 7 |

### 5.9 Deletion and data-rights threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Partial deletion on failure | Account or data partially deleted when an action fails | Account deletion fails safely; export failure leaves data unchanged; app does not partially delete silently | `AC-S30`, `AC-S31`, `WF-08` |
| Deletion not propagated | Deleted object still accessible in some store | Live revocation/removal plus purge path; retention and purge timing configurable under OPEN-05 | `AC-S30`, `DATABASE_ARCHITECTURE.md` |
| Export not restricted | Unauthorized download of export | Authenticated user request, authenticated download, progress or completion | `AC-S31`, `PRIV-05` |
| Data correction misuse | User or attacker changes data improperly | Correction requires re-authentication; usage/billing correction through support | `AC-S32`, `PRIV-06` |

### 5.10 Operational and audit threats

| Threat | What it means | Mitigations | Acceptance criterion |
| --- | --- | --- | --- |
| Operator access abused | Powerful access used without control | Least-privilege roles, restricted backup access, audit logging with correlation ids, no content in logs | `AC-S28`, `AC-S13`, `OPS-01` |
| Logging leaks content | Logs capture message, document, password, or token content | Content-free logging by design | `AC-S28`, `OPS-01` |
| No health visibility | Service health unknown | Health checks exposed | `AC-S29`, `OPS-01` |
| Dependency risk | Vulnerable or unexpected dependency introduced | Pinned and verified dependencies, lockfile review, secret and dependency hygiene in workflow | `ENGINEERING_STANDARDS.md` |

## 6. Measurable acceptance criteria mapping

The threat model uses the same acceptance criteria as `SECURITY_ARCHITECTURE.md`. Each threat above is tied to one or more of `AC-S1` through `AC-S32`. Those criteria are the testables. If a threat has no mapped criterion, that is a defect in the model.

## 7. Residual risk

These risks remain after mitigation and should be tracked rather than hidden:

- **Single provider outage.** One provider at launch means an outage can block AI features until a second provider or fallback is added later.
- **Prompt injection is reduced, not claimed solved.** User content is untrusted; defenses reduce exposure but do not guarantee perfection.
- **Provider retention under standard terms is not zero by default.** Disclosure and legal review are required before production use.
- **Operational access is powerful.** Least privilege, audit, and backup protection reduce risk but do not remove it.
- **Retention and purge timing are not fixed.** OPEN-05 must later fix the timing; until then, the architecture supports configurable purge and retention.
- **Beta distribution, signing keys, and legal basis are separate concerns.** They have their own risk and owner decisions.

Residual risk is listed so reviewers can see what still depends on later decisions and testing.

## 8. Diagram: trust boundaries and threats

```
[Device] --(TLS only, not authoritative)--> [Backend API]
                                                      |
                                           +-- authn / authz boundary
                                                      |
                                           +-- secrets boundary (server-side only)
                                                      |
                                           +-- untrusted input boundary (uploads, extracted text, context)
                                                      |
                                           +-- AI gateway boundary (provider keys server-side, context only when selected)
                                                      |
                                                      v
                                               [Provider]
                                                      |
   [Backups] <-- encrypted, restricted, restore-tested -- [Live data]
                                                      |
                                           +-- operator boundary (least privilege, audited, no content in logs)
                                                      |
                                                      v
                                               [Audit / logs] (content-free, correlation ids)
```

This diagram matches the text above. It shows the main trust boundaries and where the major mitigations sit.

## 9. Review triggers

The threat model should be revisited when:

- A new endpoint, workflow, or AI-related behavior is added.
- A provider, email provider, or storage backend is chosen.
- Retention, deletion, or log retention is decided under OPEN-05.
- A real incident or near-miss occurs.
- The prompt-injection test results change the understanding of residual risk.

## 10. What this threat model does not claim

- It does not claim the system is unhackable.
- It does not claim provider models are safe by default.
- It does not claim backups are infallible.
- It does not claim logging is complete enough for every future incident.
- It does not invent retention periods or claim provider retention is zero.

## 11. Consistency with security architecture

This document uses the same assets, mitigations, and acceptance criteria as `SECURITY_ARCHITECTURE.md`. If a threat here is not reflected there, or a mitigation there is not reflected here, the package is inconsistent and should be corrected together.
