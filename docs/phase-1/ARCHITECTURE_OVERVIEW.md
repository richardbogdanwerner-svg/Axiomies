# AXIOMIES — Phase 1 Architecture Overview

**Status:** Phase 1 proposed architecture package — for owner architecture review  \
**Version:** 1.0 (proposed)  \
**Date:** 2026-12-30  \
**Branch:** `phase-1/architecture-foundation`  \
**Repository:** `richardbogdanwerner-svg/Axiomies`  \
**Baseline:** `main` at `89f0c66450c1a80619099637e8bf612da80d934b` (Phase 0 merged; empty `main` tree now contains `docs/phase-0` and `docs/PROJECT_STATUS.md`)

## 1. Authority and record of decisions

This package records a **proposed** Phase 1 architecture. It is not yet approved. It will be reviewed, then approved or changed by the owner and project team.

Every technology, pattern, and requirement listed here has a reason in this package or in a linked Phase 0 document. Alternatives and rejected options are recorded in `ARCHITECTURE_DECISIONS.md`. The package does **not** silently approve any owner decision.

The package follows the same operating rules as Phase 0: no force-push, no history rewrite, focused branches, and `/AIUNSLOP` for all claims.

## 2. Purpose of this phase

Phase 1 turns the approved Phase 0 product foundation into a technically sound architecture for the AXIOMIES Android-first closed beta.

The objective is a coherent system that can support the signature exam-preparation workflow and its supporting screens, without adding unnecessary services, regions, or abstractions before the core works. Simplicity is a design decision, not a limitation.

This phase does **not**:
- implement application code
- select a production AI provider
- activate a hosting provider, subscription, domain, or paid service
- create provider accounts, credentials, or spend
- approve OPEN-03, OPEN-05, or OPEN-06

This phase **does**:
- audit the current repository and Phase 0 documents
- propose Android, backend, AI gateway, database, security, infrastructure, API, and engineering foundations
- record comparable options, trade-offs, and rejected ideas
- define measurable security acceptance criteria and testable requirements
- keep all Phase 0 requirements accountably mapped to the architecture

## 3. What Phase 1 proposes

| Workstream | File | What this phase answers |
| --- | --- | --- |
| P1.1 Architecture discovery | `ARCHITECTURE_OVERVIEW.md` and `ARCHITECTURE_DECISIONS.md` | Requirements, constraints, dependencies, risks, and unresolved owner decisions carried into Phase 1 |
| P1.2 Android architecture | `ANDROID_ARCHITECTURE.md` | Application layers, components, offline behavior, localization, accessibility, and token storage for the Android-first MVP |
| P1.3 Backend architecture | `BACKEND_ARCHITECTURE.md` | Modular monolith in Python and FastAPI, PostgreSQL, auth, validation, background jobs, file processing, rate limits, usage accounting, logging |
| P1.4 AI gateway | `AI_GATEWAY_ARCHITECTURE.md` | Provider-independent gateway contract with adapters, model selection, normalization, streaming, errors, retries, usage, cost controls, and privacy-aware context |
| P1.5 Database and data lifecycle | `DATABASE_ARCHITECTURE.md` | Tables, relationships, ownership, encryption at rest, backup protection, deletion propagation, retention boundaries set by owner, export, and migrations |
| P1.6 Security architecture | `SECURITY_ARCHITECTURE.md` | Authn, authz, secrets, encryption, file upload validation, prompt injection, data isolation, abuse prevention, rate limiting, backup security, audit logging, and measurable acceptance criteria |
| P1.7 Infrastructure evaluation | `INFRASTRUCTURE_EVALUATION.md` | Hosting options compared on latency, data protection, operational complexity, cost, scalability, backups, and monitoring, without selecting a provider or region |
| P1.8 Engineering standards | `ENGINEERING_STANDARDS.md` | Repository layout, branches, commits, formatting, static analysis, testing, CI, dependency management, versioning, documentation, and security review requirements |

Contracts are written together in `API_CONTRACT.md` so the Android app, backend, and AI gateway agree on the same contract. Threat modeling is written separately in `THREAT_MODEL.md` and cross-referenced from the security document.

## 4. Product constraints carried into architecture

These constraints come from Phase 0 and are binding on the architecture. Any Phase 1 proposal that breaks one of them must be rejected or escalated to the owner.

| Constraint | Where it lives |
| --- | --- |
| Android-first | `PROJECT_CHARTER.md` and `A-02` |
| Initial audience and market: students in Indonesia | `PRODUCT_REQUIREMENTS.md`, `STUDENT_VALIDATION_PLAN.md` |
| Bahasa Indonesia and English | `ONB-01`, `CHAT-07`, and `PRODUCT_REQUIREMENTS.md` |
| Multi-provider AI architecture | `A-03`, `PD-03`, `MVP_SCOPE.md` |
| Free-only closed beta | `PD-05`, `BILL-01`, `BILL-02`, `MVP_SCOPE.md` |
| Provider-independent application architecture | `PD-03`, `AI_PROVIDER_EVALUATION.md` |
| User-controlled personal context | `PD-07`, `CHAT-04`, `CHAT-05`, `NOTE-02` |
| Privacy and security built into the architecture | `PRIV-01`, `PRIV-02`, `PRIV-03`, `PRIV-07`, and security requirements in Phase 0 |
| No custom operating system | `PROJECT_CHARTER.md` |
| No unnecessary microservices | `MVP_SCOPE.md` and this document |
| No speculative infrastructure | `ARCHITECTURE_DECISIONS.md` (`ADR-I3`, `ADR-I4`) and `/AIUNSLOP` |
| No fake functionality | `PROJECT_CHARTER.md` and `/AIUNSLOP` |

## 5. Problems this architecture is meant to solve

1. A student brings documents and notes, then gets explanations, practice, a plan, and progress in one Android app.
2. The app talks to AI without ever storing provider API keys.
3. The backend enforces identity, authorization, entitlements, spending, and limits, and never trusts the client.
4. Uploaded files, extracted text, and selected context are untrusted input and handled accordingly.
5. Every object is owned, isolated, encrypted, and deletable in a way the owner can later approve precisely.
6. The system can stream AI answers, fail safely, retry safely, and preserve history and usage without corruption.

## 6. High-level system shape

The Phase 1 system shape is intentionally simple. A single backend service hosts the REST API and background work. The Android app is the only client in the MVP. No extra services, regions, or message buses are proposed.

```
[Mobile user in Indonesia]
        |
        v
[Azure/ AWS/ GCP/ PaaS in one approved region]   <-- region/provider/budget: OPEN-06, not approved
        |
        v
[AXIOMIES Android app (Kotlin, Compose, Material 3)]
   - UI, state, navigation
   - offline cache for read-only content
   - Android Keystore-backed token storage
   - no provider API keys, no secrets
        |
        v
[AXIOMIES backend API (HTTPS)]
   - auth + authorization
   - REST + SSE streaming
   - file upload and processing
   - usage accounting and cost controls
   - authz on every object
   - structured logs, no content
        |
        +-----> [AI gateway] -----> [one approved provider, OPEN-03]
        |
        +-----> [PostgreSQL] (users, conversations, messages,
        |         documents, notes, study sets, sessions,
        |         usage, preferences, jobs, metadata)
        |
        +-----> [encrypted object storage] (original files,
        |         extracted text, exports, backups)
        |
        +-----> [managed secret store] (provider keys, DB creds,
        |         signing keys, email secrets)
        |
        +-----> [transactional email provider] (auth emails,
                  resets, notices) -- provider not selected, OPEN-07
```

Diagrams in this package are tools for understanding, not decoration. Each diagram is tied to a written description in the same file.

## 7. What this phase deliberately keeps simple

These decisions are proposed for the MVP and are labeled as such. They can be revisited when there is real evidence, not preference.

- One backend service, not a microservice fleet.
- One production AI provider behind a provider-neutral gateway, not multiple providers or automatic fallback.
- Lexical document retrieval instead of embeddings or a vector store in the MVP.
- Local reminders only, not push infrastructure.
- Operator tooling through scripts and database access, not an admin console.
- One region for the first deployment, if the owner approves a region through OPEN-06.
- No multi-region replication, CDN, Redis, or queue platform unless Phase 1 or later evidence justifies them.

## 8. What this phase leaves for the owner

Some questions affect the architecture but are not resolved in Phase 1. This package designs interfaces and assumptions for them where safe, and records the open question.

| Decision | Owner-owned | How Phase 1 handles it |
| --- | --- | --- |
| OPEN-03: first AI provider, evaluation-only access, account owner, key custody, spend cap, data terms | Yes | Gateway contract stays provider-independent. No provider is approved. Evaluation-only access and production selection stay with the owner. |
| OPEN-05: data retention, deletion, backups, and logging | Yes | Data model and security design support configurable retention and deletion. No retention period or retention rule is invented in this phase. |
| OPEN-06: hosting provider, region, and monthly budget | Yes | Infrastructure document compares options and recommends a shape, not a specific provider, region, or price. No cloud resource, subscription, domain, or spend is activated. |
| OPEN-04: legal basis, age, privacy policy, terms | Yes | Architecture designs for an 18+ closed beta with deletion, consent, and disclosure records, but does not draft legal documents or make legal conclusions. |
| OPEN-07: auth and email provider | Yes | Backend designs email+password with verification and reset behind interfaces. The email provider is not selected. |
| OPEN-01 and OPEN-02: prices, payments | Yes | Architecture enforces server-authoritative entitlements and limits; it does not invent prices or add payment collection. |
| OPEN-09: beta distribution and signing keys | Yes | Phase 1 CI/CD plan leaves release signing owner-gated. |

## 9. How this package is organized

The twelve required deliverables are:

1. `ARCHITECTURE_OVERVIEW.md`
2. `ANDROID_ARCHITECTURE.md`
3. `BACKEND_ARCHITECTURE.md`
4. `AI_GATEWAY_ARCHITECTURE.md`
5. `DATABASE_ARCHITECTURE.md`
6. `SECURITY_ARCHITECTURE.md`
7. `INFRASTRUCTURE_EVALUATION.md`
8. `API_CONTRACT.md`
9. `ENGINEERING_STANDARDS.md`
10. `ARCHITECTURE_DECISIONS.md`
11. `THREAT_MODEL.md`
12. `PHASE_1_STATUS.md`

This overview orients the reader. The rest of the package is written so that:
- each file can be read on its own,
- each file cross-references the others where it matters,
- diagrams match the text, not the other way around.

## 10. Requirements traceability

Every Phase 0 functional and non-functional requirement is mapped to the Phase 1 architecture in the relevant file. The mapping is repeated where it protects consistency. The short form is:

| Group | Requirement IDs | Primary Phase 1 home |
| --- | --- | --- |
| ACC | ACC-01 to ACC-05 | `BACKEND_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `API_CONTRACT.md`, `DATABASE_ARCHITECTURE.md` |
| PRIV | PRIV-01 to PRIV-07 | `SECURITY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `USER_WORKFLOWS.md` cross-references in `API_CONTRACT.md` |
| ONB | ONB-01, ONB-02 | `ANDROID_ARCHITECTURE.md`, `BACKEND_ARCHITECTURE.md`, `API_CONTRACT.md` |
| CHAT | CHAT-01 to CHAT-07 | `AI_GATEWAY_ARCHITECTURE.md`, `API_CONTRACT.md`, `ANDROID_ARCHITECTURE.md`, `BACKEND_ARCHITECTURE.md` |
| HIST | HIST-01 to HIST-03 | `DATABASE_ARCHITECTURE.md`, `API_CONTRACT.md`, `ANDROID_ARCHITECTURE.md` |
| DOC | DOC-01 to DOC-05 | `BACKEND_ARCHITECTURE.md`, `API_CONTRACT.md`, `DATABASE_ARCHITECTURE.md`, `THREAT_MODEL.md` |
| NOTE | NOTE-01, NOTE-02 | `DATABASE_ARCHITECTURE.md`, `API_CONTRACT.md`, `ANDROID_ARCHITECTURE.md` |
| STUDY | STUDY-01 to STUDY-07 | `DATABASE_ARCHITECTURE.md`, `API_CONTRACT.md`, `BACKEND_ARCHITECTURE.md`, `ANDROID_ARCHITECTURE.md` |
| USE, BILL, SET, OPS | USE-01, USE-02, BILL-01, BILL-02, SET-01, SET-02, OPS-01, OPS-02 | `BACKEND_ARCHITECTURE.md`, `API_CONTRACT.md`, `DATABASE_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `INFRASTRUCTURE_EVALUATION.md` |

Assumptions AS-01 to AS-06 from `MVP_SCOPE.md` are treated as unproven in this architecture. They inform what the architecture must support, not what it claims about users.

## 11. Critical design principles

1. **Server is the authority.** Identity, authorization, entitlements, usage, spending, and limits are enforced on the server. The client is a view and an input device.
2. **Provider keys stay server-side.** Android never holds provider API keys. The gateway is the only server component that talks to provider APIs.
3. **User context is explicit and inspectable.** Content is sent to AI only when the user selects it, and only the selected content is sent.
4. **Untrusted input is untrusted.** Uploaded files, extracted text, and selected context are treated as untrusted everywhere they flow.
5. **Failure must be recoverable and honest.** Streaming replies, jobs, uploads, and retries have explicit states. Nothing fake is shown.
6. **Security has measurable acceptance criteria, not slogans.** Each major risk has at least one test or checkable behavior.
7. **Keep the first deployment simple and reversible.** Architecture supports later changes, but does not pre-build them.

## 12. Initial verdict for architecture review

**READY FOR ARCHITECTURE REVIEW**

This package is complete enough to be reviewed as a coherent Phase 1 architecture proposal. It is not yet approved. It is submitted for owner review with these open items:

- OPEN-03, OPEN-05, and OPEN-06 are not approved here and do not need to be merged into the architecture as fixed facts.
- The architecture proposes a clear shape, contracts, and trade-offs for those open items, so they can be decided without breaking the rest of the design.
- No provider, cloud resource, domain, credential, or paid service is activated.

If the owner approves the overall shape, the detailed files can be used as the basis for implementation planning in later phases. If the owner changes a core decision, this package changes first.
