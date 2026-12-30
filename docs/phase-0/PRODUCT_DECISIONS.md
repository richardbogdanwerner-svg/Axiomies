# AXIOMIES — Product Decisions

**Status:** Phase 0 register — revision 2 for owner review  
**Date:** 2026-12-30  
**Related:** [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md), [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md)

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
| PD-03 | One production AI provider at first, behind a provider-independent gateway. The provider is not selected in Phase 0. [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md) records a recommendation for owner decision (OPEN-03). A second adapter is added only when it serves a validated user need. | Multi-provider is an architecture requirement, not a launch promise. One provider keeps the first release testable, while a provider-neutral gateway avoids premature lock-in. |
| PD-04 | AXIOMIES-managed provider access for the MVP; no bring-your-own-key (BYOK). | Consumer AI subscriptions such as ChatGPT Plus/Pro and Claude Pro/Max are billed separately from API accounts and do not automatically provide API access. BYOK adds key custody, billing confusion, and abuse risk. Revisit after beta. |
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
| PD-17 | Student validation is a planned gate: discovery interviews, a material-format probe, a prototype test, and beta measurement run per [STUDENT_VALIDATION_PLAN.md](STUDENT_VALIDATION_PLAN.md). No validation has occurred yet and no findings are recorded. | The exam-preparation thesis and assumptions AS-01 to AS-06 are unproven. Building or opening a beta without user evidence would violate /AIUNSLOP. |

## 3. Decisions requiring owner approval

These affect money, legal commitments, user trust, credentials, or external accounts. The table shows whether each item blocks Phase 1 architecture or only a later implementation gate. A "No" in the Phase 1 column does not reduce owner authority; it means Phase 1 can design an interface or record an assumption without depending on that choice.

| ID | Question | Proposal | Blocks Phase 1 architecture? | Needed before |
| --- | --- | --- | --- | --- |
| OPEN-01 | Subscription prices and plan packaging (number of tiers, limits, model access). | Start beta with Free only. Validate willingness to pay and usage cost before fixing prices. | No | Phase 6 and public launch |
| OPEN-02 | Payment channel, merchant account, tax handling. | Google Play Billing for digital subscriptions; no integration until owner approves credentials. | No | Phase 6 |
| OPEN-03 | First AI provider, evaluation-only access, model allowlist, account owner, API key custody, monthly spend cap, data-processing terms. | Evaluated OpenAI API and Anthropic Claude API; see [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md). Recommendation only: Anthropic Claude API is the preferred candidate for the first provider, with Claude Sonnet 5.6 as default candidate and Claude Haiku 5.5 as economy candidate. Published Indonesian Global-MMLU data does not prove Anthropic is superior to OpenAI, and Global-MMLU is not an educational explanation benchmark. Both providers must undergo the same bilingual AXIOMIES evaluation before production provider selection. Evaluation-only access is not production approval: the owner may separately authorize limited evaluation-only accounts, credentials, terms acceptance, and a capped evaluation budget for both providers. That limited authorization selects no production provider and permits no production use. Account owner, production credential authorization, production hard monthly spend cap, production terms/DPA, and ZDR or region needs remain pending. No account, credential, evaluation access, or spend is authorized now. Re-verify prices before any spend. | No — the gateway contract stays provider-independent. | Phase 3 implementation, any provider account or credential, and any provider spend; separate evaluation-only authorization before the bilingual evaluation |
| OPEN-04 | Legal basis for personal data (Indonesia PDP Law), minimum age, parental consent, privacy policy and terms. | Closed beta for users aged 18+. Draft privacy policy and terms before any external beta user; legal review before launch. | No — Phase 1 can design for an 18+ closed beta with deletion and consent records. | Any external beta user (Phase 8) and public launch; draft privacy policy and terms before beta |
| OPEN-05 | Data retention. | Conversations, documents, notes, and study sets stay until the user deletes them. Deleted data is purged from live systems immediately and from backups within 30 days. Operational logs keep metadata, not content, for 30 days. Provider retention follows provider terms. | Yes — retention, deletion, backups, and logging shape the data model and security design. | Phase 1 architecture sign-off |
| OPEN-06 | Hosting provider, region, and monthly infrastructure budget. | Singapore region for latency to Indonesia; managed PostgreSQL; no paid service activated before approval. | Yes — hosting provider, region, and budget shape deployment, data residency, backups, secrets, and CI/CD design. | Phase 1 architecture sign-off; no paid service before approval |
| OPEN-07 | Authentication methods and email delivery provider. | Email + password with email verification and password reset. Google Sign-In post-MVP. Transactional email needs an approved provider. | No — auth and email sending can stay behind interfaces. | Phase 3 account implementation and email provider activation |
| OPEN-08 | Repository license. | No license for now (all rights reserved). The repository is public, so a license decision is needed before outside contributions. | No | Before external contributions |
| OPEN-09 | Beta distribution channel and signing key custody. | Google Play closed testing, 18+; owner holds the upload and signing keys. | No — the Phase 1 CI/CD plan leaves release signing owner-gated. | Phase 8 beta release |
| OPEN-10 | Bring-your-own-key or connecting users' existing AI subscriptions. | Defer. Consumer AI subscriptions are not API access. Re-evaluate only if beta users ask for a specific provider they already pay for. | No | Post-MVP |
| OPEN-11 | Trademark and brand-asset clearance for "AXIOMIES". | Owner/legal check before public marketing. | No | Before public marketing and public launch |

### Phase 1 architecture blockers

Only **OPEN-05** and **OPEN-06** must be approved before Phase 1 architecture is finalized. Phase 1 can start after the owner approves this revised Phase 0 package; design work that does not depend on those two decisions can proceed while the owner decides them.

**OPEN-03** does not block the provider-neutral AI Gateway contract, but it blocks Phase 3 implementation and any provider account, credential, or spending. Evaluation-only access for both providers is a separate, limited owner authorization under OPEN-03; it does not approve a production provider. The provider recommendation is not a selection.

Every other OPEN item blocks only the later gate named in the table. Nothing in this section authorizes an external service, paid cost, credential, legal commitment, or public release.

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
| Locking the first AI provider before evaluation | Rejected | OpenAI and Anthropic are compared in AI_PROVIDER_EVALUATION.md. A recommendation is not owner approval. |

## 5. Changing a decision

- New reversible decisions: add a PD row in the same pull request that relies on it.
- Changes to A-rows or OPEN decisions: require owner approval in writing (issue or pull request comment) before merge.
- Rejected or deferred items may be reopened only with new evidence, not preference.
- For OPEN-03, new pricing or evaluation evidence may update [AI_PROVIDER_EVALUATION.md](AI_PROVIDER_EVALUATION.md) without selecting a provider. Selection, credentials, and spending still require owner approval.
