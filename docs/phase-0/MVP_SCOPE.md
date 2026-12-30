# AXIOMIES — MVP Scope

**Status:** Phase 0 revised package for owner review (revision 2)  
**Date:** 2026-12-30  
**Related:** [PROJECT_CHARTER.md](PROJECT_CHARTER.md), [PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md), [USER_WORKFLOWS.md](USER_WORKFLOWS.md), [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md), [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md), [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md)

## 1. MVP statement

For a student in Indonesia who has an exam and their own study materials, AXIOMIES turns those materials into explanations, practice questions, a study plan, and a progress list in one Android app.

The MVP is a **closed beta**, in **Bahasa Indonesia and English**, on the **Free plan only**, with **no real payments**. It implements a thin slice of three pillars (Intelligence, Knowledge, Productivity) around one connected workflow. Automation and Ecosystem are out of scope.

## 2. In scope

| Capability | MVP boundary |
| --- | --- |
| Accounts | Email + password, email verification, password reset, session renewal, sign out, in-app account deletion, account-data correction, access and export (OPEN-07, OPEN-04, PRIV-05 to PRIV-07). |
| AI chat | Streaming replies, stop, retry, markdown and math rendering, model choice from the server list, professional tone, localized errors. |
| Conversations | List, auto-title, rename, delete, restore history, incomplete-message states. Not included: search, folders, sharing. |
| Documents | Upload PDF (text layer), TXT, Markdown; server processing; preview; delete; per-plan limits. Not included: OCR, scanned PDFs, images, DOCX. |
| User-controlled context | User selects documents and saved notes per conversation/message. Context budget shown before send. No default exposure of the library. |
| Saved notes | Save an AI reply as a note or write one; attach as context; edit; delete. No automatic memory. |
| Study workspace | Study sets with materials, AI study brief, practice questions with self-assessment, editable study plan, local reminders, progress. |
| Usage and plan | Server-authoritative Free entitlements, usage screen, limit messages, read-only plan screen. No checkout. |
| Settings | Language, theme, account and data correction, data access and export, provider data-processing notice, granular delete controls, about/licenses, sign out. |
| Backend and operations | Provider-independent AI Gateway with one production provider, server-side auth and authorization, usage accounting and reservations, rate limits, global spend cap, health checks, structured logs without content, migrations, encrypted storage, encrypted backups with restore testing, server-side secret management, provider data-processing disclosure (PRIV-01 to PRIV-04). |

## 3. Out of scope for the MVP

- Custom OS, launcher, widgets, shortcuts, share targets.
- Workflow builder, scheduled AI actions, external app integrations, tool execution.
- Google Sign-In, social login, passkeys, multi-factor authentication.
- Bring-your-own-key or connecting consumer AI subscriptions.
- Real payment collection, in-app purchases, referral credits, paid plans.
- OCR, handwriting recognition, image input, voice input, DOCX, spreadsheets, slides.
- Web app, desktop app, iOS app, browser extension.
- Standalone projects, general task inbox, system calendar sync, push notifications.
- Team sharing, public links, community content.
- Full-text search across everything, automatic memory, embeddings or vector database.
- Admin web console. Operator tasks use scripts and database access in the first beta.

Anything not listed in section 2 is out of scope by default. Adding scope requires updating this file and PRODUCT_REQUIREMENTS first.

## 4. Signature workflow in the MVP

1. Student creates a study set: subject, exam date, and selected documents.
2. Student generates a study brief: key concepts, explanations, source references.
3. Student reviews practice questions, reveals answers, marks "got it" or "review".
4. Student generates a study plan from the brief and exam date, then edits sessions.
5. Student sets local reminders for sessions.
6. Student marks sessions done; progress updates on the study set.
7. Student can open a chat from the study set with the same materials attached, ask follow-up questions, and save useful replies as notes.

This workflow must work end to end with real data before beta. Disconnected features that do not complete a step are not useful.

## 5. Assumptions to validate in beta

No user interviews have been done yet. These assumptions are unproven. [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md) defines the discovery interviews, material-format probe, prototype test, and beta measurement that will test them. No validation has occurred and no findings exist.

| ID | Assumption | How the validation plan tests it | Risk if false |
| --- | --- | --- | --- |
| AS-01 | Students have text-based PDF or text materials for their exams. | Measure upload success and scan-only rejection rate. | If scans dominate, OCR moves earlier. |
| AS-02 | Students will upload materials when the value is clear. | Track upload-to-first-study-set conversion. | Signature workflow fails if upload is rejected. |
| AS-03 | A generated brief, questions, and plan save more time than they cost. | Track workflow completion and return use. | The AI layer is decorative; rethink the workflow. |
| AS-04 | A single Android app is better than the tools students already combine. | Compare workflow completion and repeat use. | Product has no reason to exist. |
| AS-05 | AI explanations in Bahasa Indonesia are good enough for exam subjects. | Sample outputs across common subjects; collect in-app "helpful" feedback later. | Language quality becomes a blocker. |
| AS-06 | Some students will pay enough to cover AI and infrastructure cost. | Beta willingness-to-pay question; usage cost per active user. | Subscription model needs change. |

## 6. Beta success signals (targets are hypotheses)

- Activation: a new user creates a study set with at least one ready document.
- Core value: at least one completed practice session and one completed plan task.
- Retention: users return to a study set before their exam date.
- Reliability: crash-free sessions at or above 99%, and provider/network failures handled without data loss.
- Cost guardrail: AI cost per active beta user stays under the monthly cap set with OPEN-03.
- Every failure state occurs with an honest message and a next step.

Discovery and prototype thresholds are proposed in [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md). Final beta targets will be set with the owner before Phase 8 using discovery findings; they are hypotheses, not commitments now.

## 7. Beta cohort and gates

**Proposed cohort:** 20 to 50 students aged 18+ in Indonesia via Google Play closed testing, invited by code or email list (OPEN-09). Distribution, consent, and account deletion must be ready first.

**Beta release gates**

- [ ] Phase 0 revised package approved; OPEN-05 and OPEN-06 resolved before Phase 1 architecture sign-off; later OPEN items resolved before their gates.
- [ ] Discovery interviews and material-format probe (V0/V1) complete; aggregate findings reviewed by owner without personal data in the repository.
- [ ] Phase 2 concept test (V2) complete and workflow issues addressed before beta.
- [ ] Phases 1 to 6 complete: architecture, design system, AI core, knowledge, study workflow, usage and limits.
- [ ] End-to-end signature workflow verified on a release build with real backend and provider.
- [ ] Security tests pass: access control, limit bypass, upload handling, prompt injection containment, secret scan clean.
- [ ] Privacy policy, terms, age policy, and data-retention behavior approved by owner (OPEN-04, OPEN-05).
- [ ] Encryption at rest, encrypted backups with a recorded restore test, server-side secret management, provider data-processing disclosure, and data access, correction, export, and deletion verified (PRIV-01 to PRIV-07).
- [ ] Provider account, spend cap, credentials, data-retention settings, and provider terms approved and stored only in server secrets (OPEN-03, OPEN-06).
- [ ] Monitoring, backup, rollback, and incident contact documented.
- [ ] Store listing, community guidelines, and support channel ready.
- [ ] No public release without explicit owner authorization.

## 8. What is intentionally thin

- One AI provider behind a real gateway; the provider is not selected yet (OPEN-03, see [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md)); a second provider is post-MVP.
- Lexical document retrieval (PostgreSQL text search and chunk selection) instead of embeddings in the MVP; quality is measured before adding a vector store.
- Free plan only; plan UI is real but read-only.
- Local reminders only; no push infrastructure.
- Operator tooling is scripts, not an admin console.
- Study brief and plan generation are synchronous background calls with progress states; no queue orchestration platform unless Phase 1 justifies it.

## 9. Scope change rule

New scope is accepted only when it is needed to complete the signature workflow or to fix a verified security, privacy, or reliability problem. Record the change in PRODUCT_DECISIONS and update this file before implementation.
