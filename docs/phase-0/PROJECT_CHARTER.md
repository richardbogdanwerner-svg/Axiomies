# AXIOMIES — Project Charter

**Status:** Phase 0 revised package for owner review (revision 2)  
**Version:** 2.1 — re-established under Master Directive V2; revised after owner review  
**Date:** 2026-12-30

## 1. Project identity

| Field | Value |
| --- | --- |
| Product | AXIOMIES |
| Tagline | Intelligence, Unified. |
| Product type | AI-powered digital platform |
| Initial platform | Native Android |
| Initial audience | Students |
| Initial market | Indonesia |
| Languages | Bahasa Indonesia and English |
| AI strategy | Multi-provider |
| Business model | Subscription |
| Development workflow | GitHub-first |
| Quality standard | /AIUNSLOP (Master Directive V2, section 03) |

## 2. Repository audit (2026-12-29)

- Repository: `richardbogdanwerner-svg/Axiomies`, public, default branch `main`.
- `main` tip: `641c1cf` — an empty tree. The only history is the GitHub initial commit and the commit that removed the generated README.
- No application code, documentation, tests, CI configuration, license, or releases exist.
- Branch protection and secret scanning are disabled on `main`.
- No existing project work needs preservation. Earlier planning notes were never committed and do not bind this project.
- Phase 0 documents (seven files, including this charter) are committed on branch `docs/phase-0`. `main` is not merged without owner authorization.

## 3. Problem and target user

Students in Indonesia often study from PDFs, notes, and chat replies spread across unrelated tools. Generic AI chat does not know their materials, cannot turn explanations into a plan, and does not track progress.

**Primary user for the MVP:** a student in Indonesia preparing for a specific exam with their own learning materials.

**Job to be done:** "Help me understand my materials and prepare for my exam in the time I have."

**Validation status:** this thesis and its user assumptions are not yet validated with students. [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md) defines the discovery and beta work; no interviews have run and no validation findings exist.

## 4. Product thesis and strongest differentiator

The strongest differentiator is the **connected exam-preparation loop**: a student brings their own materials, gets explanations and practice, receives a study plan, and tracks completion in one Android app. Chat is a commodity; the connection between materials, AI help, plan, and progress is the product.

This thesis is not yet validated with real students. It is the main assumption set for discovery and beta testing (see [MVP_SCOPE.md](MVP_SCOPE.md) and [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md)).

### Weak ideas challenged

- **"Use any AI service" does not mean consumer subscriptions work through APIs.** ChatGPT Plus/Pro and Claude Pro/Max are billed separately from API accounts and do not automatically provide API access. The MVP uses AXIOMIES-managed provider access; bring-your-own-key (BYOK) is deferred (OPEN-10). Provider comparison is in [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md); the first provider is not selected yet (OPEN-03).
- **"AI operating system" is an ambition, not an MVP requirement.** AXIOMIES is not a custom OS. Launchers, widgets, automation, and deep external integrations come only after the core is reliable.
- **Five pillars do not mean five products in one release.** The MVP implements a thin slice of Intelligence, Knowledge, and Productivity. Automation and Ecosystem are deferred.
- **Do not add productivity features that the exam workflow does not use.** Tasks exist to execute the study plan, not as a general to-do app in the MVP.

## 5. MVP boundary

The MVP is a closed beta for Android with a Free plan only. Its main promise is: **for a student who has an exam and study materials, AXIOMIES turns those materials into explanations, practice questions, a study plan, and a progress list.**

Detailed scope, exclusions, and beta gates are in [MVP_SCOPE.md](MVP_SCOPE.md). Requirements are in [PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md). Workflows are in [USER_WORKFLOWS.md](USER_WORKFLOWS.md).

## 6. Long-term pillars and phase order

The five pillars describe the long-term platform:

1. Intelligence — multi-provider AI, conversations, model choice, later routing and tools.
2. Knowledge — documents, notes, search, saved items, user-controlled memory.
3. Productivity — study workspace, tasks, projects, calendar, reminders, dashboard.
4. Automation — user-approved workflows and scheduled actions.
5. Ecosystem — widgets, shortcuts, notifications, future desktop and web clients.

Phases are executed in order. A phase starts only when the prior gate passes:

| Phase | Deliverable | Gate |
| --- | --- | --- |
| 0 | Charter, requirements, scope, workflows, validation plan, provider evaluation, decisions, status | Owner approves the revised Phase 0 package; OPEN-05 and OPEN-06 resolved before Phase 1 architecture sign-off |
| 1 | Architecture, data model, API contracts, security model, testing and CI/CD plan | Design review; dependency versions verified from official sources; OPEN-05 and OPEN-06 approved |
| 2 | Design system and core screens | Accessibility and design review of real screens; student concept test (V2) reviewed |
| 3 | AI Gateway, first provider, chat, history, model choice, usage | Evaluation-only access and capped budget for both providers approved under OPEN-03 before the bilingual evaluation; production provider, account, credentials, data terms, and spend cap approved under OPEN-03 before production use; auth/email provider approved (OPEN-07); backend and Android tests pass; secrets stay server-side |
| 4 | Upload, extraction, context selection, saved notes, search basics | User isolation and untrusted-input tests pass |
| 5 | Signature study workflow integration | End-to-end exam-preparation workflow verified |
| 6 | Server-authoritative entitlements, limits, cost controls | Abuse and limit-bypass tests pass; OPEN-01 and OPEN-02 resolved; payments only on owner approval |
| 7 | Ecosystem and external integrations | Only after core reliability targets are met |
| 8 | Quality and beta preparation | Security, QA, legal (OPEN-04), distribution (OPEN-09), and release gates pass; no public release without owner approval |

## 7. Operating rules

- **Honesty:** a feature is not "done" unless implemented, tested, documented, and committed. Status uses: planned, implemented, tested, committed, merged, released.
- **Boundaries:** Android never holds provider API keys. Entitlements and usage are enforced on the server. Uploaded files and retrieved text are untrusted input.
- **Owner approval required for:** destructive changes, credentials, paid services, public deployment, legal commitments, protected-branch merges, major architecture reversals, and privacy or security changes that materially affect users. Provider selection, evaluation-only access, account ownership, credentials, and spend follow OPEN-03; a Phase 0 recommendation is not approval, and evaluation-only access is not production approval. Phase 1 blockers and later-gate decisions are listed in [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md).
- **Autonomy:** routine, reversible engineering and documentation decisions within approved scope are made and recorded in [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md).
- **No silent scope growth:** scope changes update MVP_SCOPE and PRODUCT_REQUIREMENTS first.

## 8. Phase 0 deliverables

| Document | Purpose |
| --- | --- |
| [PROJECT_CHARTER.md](PROJECT_CHARTER.md) | Identity, problem, thesis, boundaries, phase gates |
| [PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md) | Testable functional and non-functional requirements |
| [MVP_SCOPE.md](MVP_SCOPE.md) | What is in and out of the closed beta, and its release gates |
| [USER_WORKFLOWS.md](USER_WORKFLOWS.md) | End-to-end user flows, including failure states |
| [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md) | Adopted decisions, open owner decisions, rejected ideas |
| [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md) | Practical student discovery, prototype, and beta validation plan; no findings yet |
| [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md) | OpenAI API vs Anthropic Claude API comparison and OPEN-03 recommendation with official sources |
| [../PROJECT_STATUS.md](../PROJECT_STATUS.md) | Current state, checks, risks, next task |

## 9. Phase 0 exit criteria

- [x] Repository inspected and state recorded.
- [x] Existing documentation audited (none existed).
- [x] Charter, requirements, scope, workflows, decisions, and status written.
- [x] Documents checked for contradictions on 2026-12-29 (see PROJECT_STATUS).
- [x] Owner reviewed Phase 0 revision 1 and requested provider evaluation, student validation plan, OPEN decision triage, and document updates on 2026-12-30.
- [x] Revised Phase 0 package prepared and checked for contradictions on 2026-12-30 (see PROJECT_STATUS).
- [ ] Owner approves the revised Phase 0 package.
- [ ] Owner authorizes merge of `docs/phase-0` into `main`.
- [ ] Owner approves OPEN-05 and OPEN-06 before Phase 1 architecture is finalized.

No application code starts before this gate is reviewed. Phase 1 may start after the revised package is approved, while OPEN-05 and OPEN-06 are being decided; architecture sign-off waits for both.
