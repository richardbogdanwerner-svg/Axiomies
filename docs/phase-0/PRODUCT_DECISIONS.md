# AXIOMIES — Product Decisions

**Status:** Phase 0 register  
**Date:** 2026-12-29

This register records what is fixed by Master Directive V2, what was adopted in Phase 0, what needs owner approval, and what was rejected or deferred. Later phases must not silently contradict it.

## 1. Decisions approved by the directive

| ID | Decision |
| --- | --- |
| A-01 | Product name AXIOMIES; tagline "Intelligence, Unified." |
| A-02 | Initial platform: native Android. Initial audience: students. Initial market: Indonesia. Languages: Bahasa Indonesia and English. |
| A-03 | Multi-provider AI strategy. Provider credentials never live in the Android app. |
| A-04 | Subscription business model. Entitlements and usage are server-authoritative. |
| A-05 | GitHub-first development, focused branches, no force-push, no history rewrite. |
| A-06 | /AIUNSLOP is mandatory for product, design, engineering, and honesty. |
| A-07 | Phases 0 to 8 run in order; later phases do not start before earlier gates pass. |

## 2. Decisions adopted in Phase 0

These are engineering or product-shaping decisions made within the directive. They are reversible until implementation depends on them, but changes must be recorded here.

| ID | Decision | Reason |
| --- | --- | --- |
| PD-01 | The MVP's strongest differentiator is the connected exam-preparation loop, not chat. | Chat is easy to copy. Connecting materials, explanations, practice, plan, and progress addresses the student's real job. |
| PD-02 | The MVP is a vertical slice of the signature workflow, not a general productivity suite. | Preserves focus and keeps the first release testable. |
| PD-03 | One production AI provider at first, behind a provider-independent gateway. A second adapter is added only when it serves a validated user need. | Multi-provider is an architecture requirement, not a launch promise. Two unproven providers double cost and failure modes. |
| PD-04 | AXIOMIES-managed provider access for the MVP; no bring-your-own-key (BYOK). | Consumer AI subscriptions do not provide API access. BYOK adds key custody, billing confusion, and abuse risk. Revisit after beta. |
| PD-05 | Closed beta runs on the Free plan only. Subscription screens show real plan data, but purchase is disabled until Phase 6 and owner approval. | No payment collection or merchant setup is authorized yet. Fake purchase flows are forbidden. |
| PD-06 | MVP documents: PDF with a text layer, TXT, and Markdown. OCR, scanned PDFs, images, and DOCX are deferred. | OCR is a separate reliability and cost problem. The beta must measure how often students have text-based materials. |
| PD-07 | The user explicitly chooses which documents and saved items are sent as context. No document is shared with AI by default. | User-controlled context is a core promise and reduces privacy and prompt-injection exposure. |
| PD-08 | User-controlled memory in the MVP means explicit saved notes. No automatic memory extraction. | Predictable, inspectable, and deletable behavior. |
| PD-09 | Entitlements, limits, and usage accounting are designed and enforced server-side from the first AI request. | Retrofitting enforcement is expensive and creates bypass risk. |
| PD-10 | Design direction: calm, academic, premium-minimalist. Material 3 is the base, with custom tokens. No generic AI dashboard. | Matches a study tool used daily under exam pressure. Exact tokens belong to Phase 2. |
| PD-11 | Android `minSdk` 26 (Android 8.0). `targetSdk` and dependency versions are verified and pinned in Phase 1. | Current AndroidX libraries require API 24 or higher; API 26 simplifies Keystore-backed storage and covers modern devices in Indonesia. |
| PD-12 | Initial Android navigation focuses on: Study, Chats, Usage, Settings. Documents are managed inside Study and Chat context, not as a separate empty destination. | Four destinations fit the workflow; avoids a dashboard of empty cards. Exact navigation is refined in Phase 2. |
| PD-13 | A study set is the MVP project unit. Standalone projects, task inbox, and calendar sync are post-MVP. | Keeps tasks and reminders tied to the exam workflow. |
| PD-14 | Study progress is completed tasks divided by total tasks. AI confidence ratings are not shown as progress. | Progress must be objective and user-controlled. |
| PD-15 | Practice questions use self-assessment ("got it" / "review") and reveal explanations. AXIOMIES does not claim automatic grading of free-text answers. | Avoids false precision; AI answers can be wrong. |
| PD-16 | Phase 0 documents live in `docs/phase-0/`; status lives at `docs/PROJECT_STATUS.md`. | Single location per purpose; no duplicate documents. |

## 3. Decisions requiring owner approval

These affect money, legal commitments, user trust, or external accounts. Work that does not depend on them continues; dependent work waits.

| ID | Question | Proposal | Needed before |
| --- | --- | --- | --- |
| OPEN-01 | Subscription prices and plan packaging (number of tiers, limits, model access). | Start beta with Free only. Validate willingness to pay and usage cost before fixing prices. | Phase 6 and public launch |
| OPEN-02 | Payment channel, merchant account, tax handling. | Google Play Billing for digital subscriptions; no integration until owner approves credentials. | Phase 6 |
| OPEN-03 | First AI provider, account owner, API key custody, monthly spend cap, data-processing terms. | Anthropic Claude API as first adapter. Official pricing checked 2026-12-29: Claude Haiku 5.5 $0.10 input / $0.50 output per million tokens (prompts up to 100k); Claude Sonnet 5.6 $2 / $10; Claude Opus 5.6 $4 / $20. Re-verify before any spend. Start with a hard global spend cap. | Phase 1 design finalization and Phase 3 implementation |
| OPEN-04 | Legal basis for personal data (Indonesia PDP Law), minimum age, parental consent, privacy policy and terms. | Closed beta for users aged 18+. Draft privacy policy and terms before any external beta user; legal review before launch. | Beta (Phase 8) |
| OPEN-05 | Data retention. | Conversations, documents, notes, and study sets stay until the user deletes them. Deleted data is purged from live systems immediately and from backups within 30 days. Operational logs keep metadata, not content, for 30 days. Provider retention follows provider terms. | Phase 1 security design and beta |
| OPEN-06 | Hosting provider, region, and monthly infrastructure budget. | Singapore region for latency to Indonesia; managed PostgreSQL; no paid service activated before approval. | Phase 1 deployment design and Phase 3 |
| OPEN-07 | Authentication methods and email delivery provider. | Email + password with email verification and password reset. Google Sign-In post-MVP. Transactional email needs an approved provider. | Phase 3 |
| OPEN-08 | Repository license. | No license for now (all rights reserved). The repository is public, so a license decision is needed before outside contributions. | Before external contributions |
| OPEN-09 | Beta distribution channel and signing key custody. | Google Play closed testing, 18+; owner holds the upload and signing keys. | Phase 8 |
| OPEN-10 | Bring-your-own-key or connecting users' existing AI subscriptions. | Defer. Consumer AI subscriptions are not API access. Re-evaluate only if beta users ask for a specific provider they already pay for. | Post-MVP |
| OPEN-11 | Trademark and brand-asset clearance for "AXIOMIES". | Owner/legal check before public marketing. | Before public launch |

## 4. Deferred or rejected ideas

| Idea | Status | Reason |
| --- | --- | --- |
| Custom Android launcher or "OS" replacement | Deferred to Phase 7+ | High platform risk, low connection to the first workflow. Directive forbids building an OS in the MVP. |
| Workflow builder and general automation | Deferred to Phase 7+ | Needs reliable core, permissions model, and real user demand first. |
| External app integrations (calendar, drive, notes apps) | Deferred | Validate the in-app exam workflow first. |
| OCR, image chat, DOCX | Deferred (PD-06) | Separate accuracy and cost problem. Measure need in beta. |
| Automatic memory extraction | Rejected for MVP | Surprising behavior, privacy risk. Explicit saved notes are enough. |
| Automatic answer grading claims | Rejected | Unreliable; self-assessment is honest. |
| Separate document dashboard in MVP | Rejected | Documents are meaningful inside Study and Chat, not as an empty destination. |
| Multiple cloud regions and Redis at launch | Deferred | Justify with measured load; keep the first deployment simple (Phase 1). |

## 5. Changing a decision

- New reversible decisions: add a PD row in the same pull request that relies on it.
- Changes to A-rows or OPEN decisions: require owner approval in writing (issue or pull request comment) before merge.
- Rejected or deferred items may be reopened only with new evidence, not preference.
