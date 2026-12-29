# AXIOMIES — Product Requirements

**Status:** Phase 0 draft for owner review  
**Date:** 2026-12-29  
**Related:** [MVP_SCOPE.md](MVP_SCOPE.md), [USER_WORKFLOWS.md](USER_WORKFLOWS.md), [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md)

## 1. Priorities

- **P0** — required for the closed beta. The MVP is not complete without it.
- **P1** — next after beta evidence. Not in the MVP.
- **P2** — long-term platform. Not committed to a release.

Every P0 screen must define loading, empty, error, offline (where relevant), and success states. A button that does nothing is a defect.

## 2. Primary user and jobs

**Primary user:** a student in Indonesia preparing for an exam with their own study materials (PDF, TXT, Markdown). Closed beta is for users aged 18+ until OPEN-04 is approved.

**Jobs:**
1. Understand a difficult concept from my own materials.
2. Practice with questions and check my understanding.
3. Turn my available time before the exam into a plan I can finish.
4. See what I have done and what remains.

## 3. Functional requirements (P0)

### Accounts and access (ACC)

| ID | Requirement and acceptance |
| --- | --- |
| ACC-01 | Sign up with email and password; email verification before first AI request. Passwords are stored only as a slow hash. Weak passwords are rejected with a specific reason. |
| ACC-02 | Sign in, restore session, sign out. Expired sessions renew silently; revoked sessions fail safely to the sign-in screen. |
| ACC-03 | Password reset through a time-limited, single-use email code or link. Expired or reused tokens show a clear error. |
| ACC-04 | Delete account in-app with explicit confirmation. Account becomes inaccessible immediately; personal data is purged per OPEN-05 once approved. |
| ACC-05 | Every API request is authorized server-side. A user cannot read, change, or infer another user's conversations, documents, notes, study sets, or usage. Cross-user access returns 404. |

### Onboarding (ONB)

| ID | Requirement and acceptance |
| --- | --- |
| ONB-01 | First launch lets the user choose Bahasa Indonesia or English. Bahasa Indonesia is the default for Indonesia. Choice is saved and can be changed in Settings. |
| ONB-02 | Onboarding explains the exam-preparation value in at most three short steps, then leads to sign-in/sign-up. It has no fake personalization and no permission request before a feature needs it. |

### Chat and model choice (CHAT)

| ID | Requirement and acceptance |
| --- | --- |
| CHAT-01 | Start a conversation, send a message, stream the reply token by token, and stop generation. A stopped reply is saved as incomplete and is not presented as complete. |
| CHAT-02 | Render paragraphs, lists, bold text, code blocks, and common math notation. If math cannot render, the source text remains readable. Copy message works. |
| CHAT-03 | Show only models allowed by the user's server-side plan. Show provider, model name, and a plain-language speed/depth hint. Default model is chosen per plan. The user can change model for a conversation; the choice persists. |
| CHAT-04 | Before sending, the composer shows which documents or saved notes will be included as context. User can attach or remove them. Unselected items are never sent to the provider. |
| CHAT-05 | When context exceeds the allowed input budget, block the send with a clear message and a way to remove context. Never silently truncate selected context. |
| CHAT-06 | Provider or network errors appear in the user's language with an actionable next step (retry, try later, remove context). A retry never creates duplicate messages or double usage charges. |
| CHAT-07 | Responses in the user's selected language unless the user asks otherwise. The system prompt enforces a professional tone and does not invent citations to the user's documents. |

### Conversations (HIST)

| ID | Requirement and acceptance |
| --- | --- |
| HIST-01 | Conversations are listed newest first with title, last activity, and preview. Empty list has a helpful empty state. List supports pagination. |
| HIST-02 | New conversations get an automatic title from the first message; the user can rename or delete them. Delete requires confirmation and removes messages and context links. |
| HIST-03 | Opening a conversation restores its messages in order. Failed or incomplete messages are visibly marked. |

### Documents (DOC)

| ID | Requirement and acceptance |
| --- | --- |
| DOC-01 | Upload PDF with a text layer, TXT, or Markdown. Type is verified from file content, not only the extension. Size and count limits come from the server. |
| DOC-02 | Processing shows queued, processing, ready, or failed. Success shows extracted character count and a short text preview. Failure states the reason and whether retry is possible. |
| DOC-03 | Scanned or image-only PDFs fail with a clear message that OCR is not supported in the beta. No fake "ready" state. |
| DOC-04 | User can delete a document. Delete removes stored file, extracted text, and context links; it does not delete an existing study set, but the study set shows the source is no longer available. |
| DOC-05 | Documents are private to their owner. Files are never publicly addressable. They are sent to the AI provider only when the user selects them for a request. |

### Saved notes (NOTE)

| ID | Requirement and acceptance |
| --- | --- |
| NOTE-01 | User can save an assistant message as a note, or write a note, into a study set or the Saved list. Notes have a title and body. |
| NOTE-02 | User can attach or remove a saved note as chat context. No automatic memory is created from conversations. Notes can be edited and deleted. |

### Study workspace — signature workflow (STUDY)

| ID | Requirement and acceptance |
| --- | --- |
| STUDY-01 | Create a study set with title, subject, optional exam date and time, and attached ready documents or notes. Exam date must be in the future. |
| STUDY-02 | Generate a study brief from selected materials: key concepts with short explanations, formulas or terms where relevant, and source references (document name and location when extraction provides it). Content is saved and labeled AI-generated. |
| STUDY-03 | Generate practice questions with answers and explanations. User reveals each answer, then marks "got it" or "review". No automatic grading of free-text answers (PD-15). |
| STUDY-04 | Generate a study plan from the brief and exam date: sessions with date, topic, duration, and done status. User can add, edit, reschedule, and delete sessions. The plan never silently drops user edits on regeneration; regeneration asks for confirmation. |
| STUDY-05 | Progress equals completed sessions divided by total sessions, shown as a clear fraction and progress bar. 0 of 0 shows an empty state, not 100%. |
| STUDY-06 | Local reminder per session or per study set, scheduled by the user. Notification permission is requested only when the first reminder is set. Denial leaves in-app reminders working. Reminders survive reboot and timezone change. |
| STUDY-07 | Study workspace lists study sets with exam countdown, progress, and last activity. Delete study set requires confirmation and keeps source documents and notes unless separately deleted. |

### Usage, plan, and settings (USE, BILL, SET, OPS)

| ID | Requirement and acceptance |
| --- | --- |
| USE-01 | Usage screen shows current plan, period and reset time, requests used, input and output tokens, and remaining allowance. Values come from the server; refresh reflects settled usage. |
| USE-02 | When a limit is reached, the AI action is blocked before sending, with the reason and reset time. The server rejects any bypass even if the app is modified. |
| BILL-01 | Plan screen shows the current plan and real plan details from the server. During beta the Free plan is the only active plan. Purchase controls are absent or clearly disabled; no fake checkout, no fake upgrade. |
| BILL-02 | Server computes the user's plan and entitlements. Client-supplied plan, balance, or credit values are ignored. |
| SET-01 | Settings covers language, theme (system, light, dark), account, data deletion controls, about/licenses, and sign out. |
| SET-02 | Delete options cover individual conversations, documents, notes, study sets, and the whole account, each with confirmation that names exactly what is deleted. |
| OPS-01 | Backend exposes health checks and structured logs with request correlation IDs. Message content, documents, passwords, and tokens are never written to logs. |
| OPS-02 | Global AI spend cap and per-user limits are enforced server-side and fail closed. Admin/operator configuration is not exposed in the Android app. |

## 4. Requirements after the MVP

**P1 (next, based on beta evidence)**

- Google Sign-In; data export; conversation search; note and study-set export.
- OCR for images and scanned PDFs; DOCX upload; richer source citations.
- Second AI provider adapter and user-visible provider choice; provider fallback policy.
- Calendar integration and system calendar export; push notifications for reminders.
- Standalone tasks and projects; dashboard.

**P2 (long-term platform, not committed)**

- Automation builder and user-approved external tool execution.
- Integrations with external apps and services.
- Android widgets, shortcuts, and optional launcher experiments.
- Web and desktop clients.

## 5. Non-functional requirements

| Area | Requirement |
| --- | --- |
| Platform | Native Android, Kotlin, Jetpack Compose, Material 3. `minSdk` 26 (PD-11). `targetSdk` and dependency versions pinned in Phase 1 from official sources. |
| Performance | Cold start target: 2 s or less at the median on a mid-range 2024+ device with warm OS. First token target: 4 s or less at median, 8 s or less at p95 under normal provider conditions. No network or heavy work on the main thread. Targets are measured, not assumed. |
| Offline behavior | Saved conversations and study sets are readable offline. Creating, generating, uploading, and syncing require network and show an offline state. |
| Accessibility | WCAG 2.2 AA intent: text contrast at least 4.5:1, touch targets at least 48 dp, TalkBack labels for all controls, support font scale up to 200%, no color-only status, reduced motion respected. |
| Localization | All user-facing text in string resources; no hardcoded strings. Date, time, number, and currency use locale formats. Both languages checked on every screen. |
| Security and privacy | TLS only; no cleartext traffic. Tokens stored with Android Keystore-backed protection. No provider keys or secrets in the app. Uploads treated as untrusted. Server-side authorization on every object. Prompt injection defenses in context assembly. |
| Reliability | Streaming requests are idempotent per user message. Partial output is saved with an explicit status. Provider failures never corrupt conversation history or usage balance. |
| Observability | Structured logs, correlation IDs, latency, provider error rate, token usage, and cost metrics. Alerts for spending and error spikes (Phase 1 design). |
| Testing | Unit tests for domain rules, usage accounting, and context limits; backend integration tests with a test database and fake provider; contract tests for API shape; Compose UI tests for critical flows; security tests for access control and limit bypass. |
| Build and release | Reproducible builds with pinned versions; debug and release variants; release builds minified, not debuggable, with no test data. CI checks planned in Phase 1, enabled when code exists. |
