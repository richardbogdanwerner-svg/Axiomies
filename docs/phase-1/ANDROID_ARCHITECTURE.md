# AXIOMIES — Phase 1 Android Architecture

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `API_CONTRACT.md`, `BACKEND_ARCHITECTURE.md`, `AI_GATEWAY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`

This document proposes the Android application architecture for the AXIOMIES closed beta. It follows the product identity (`A-02`), `minSdk` 26 (`PD-11`), and the MVP scope. It is written so the Android app, backend, AI gateway, and API contract all agree.

The app is Android-first, native, and focused on the exam-preparation workflow. It is not a generic AI dashboard and it is not a platform experiment.

## 1. Goals for the Android architecture

1. **Clear separation of concerns.** UI, state, navigation, data, and network each have a place.
2. **Honest state.** Every screen has loading, empty, error, offline, and success states where relevant.
3. **Survival of failure.** Network loss, session expiry, provider errors, and limits are handled without faking success.
4. **Privacy by construction.** No provider keys. No secrets. Tokens protected by Android Keystore-backed storage.
5. **Accessibility and localization from the start.** Both languages and WCAG 2.2 AA intent are part of the architecture, not a later retrofit.
6. **Offline-read, online-write.** Saved conversations and study sets are readable offline; creation, generation, upload, and syncing need the network.

## 2. Platform choices

| Choice | Decision | Reason |
| --- | --- | --- |
| Language | Kotlin | Standard modern Android language; good fit for Compose and coroutines. |
| UI toolkit | Jetpack Compose | Modern declarative UI; matches the product's focused, calm UI direction and supports accessibility and dynamic layout. |
| Design system | Material 3 with custom tokens | Material 3 is the base per `PD-10`; custom tokens carry the academic, premium-minimalist tone without inventing a new system from scratch. |
| Min SDK | 26 (Android 8.0) | `PD-11`. Covers modern devices relevant to the initial market and simplifies Keystore-backed storage and modern APIs. |
| Navigation | Compose Navigation for the four main destinations | Study, Chats, Usage, Settings (`PD-12`). Documents are managed inside Study and Chat context, not as a separate empty destination. |
| State and async | ViewModel + state hoisting + Kotlin flows | Predictable UI state, testable flows, and no heavy work on the main thread. |
| Local cache | Room for read-only saved content | Offline-readable conversations and study sets need a reliable local store; Room is the standard option. |
| Token storage | Android Keystore-backed storage for tokens | `PRIV-03` and security requirements require Keystore-backed protection and no secrets in the app. |
| Networking | Typed HTTP client with SSE support | Needed for streaming, error mapping, retry mapping, usage refresh, and contract consistency. |
| Preferences | EncryptedSharedPreferences or Keystore-backed preference store for non-secret user settings | Language, theme, and similar preferences need local persistence with minimal exposure. |
| Reminders | Local reminders via AlarmManager and WorkManager as appropriate | `STUDY-06` requires local reminders that survive reboot and timezone change; notification permission is requested only when the first reminder is set. |

Exact library versions are pinned in implementation from official sources. This architecture does not assume any specific version number.

## 3. Application layers

The app is layered so each part has one clear job.

### 3.1 Presentation

- Screens and composables.
- ViewModels hold screen state and coordinate one or a few use cases.
- State is hoisted where multiple composables need the same source of truth.
- UI state is modeled explicitly: loading, empty, error, offline, success, and partial states where they exist in the contract.

### 3.2 Domain / use-case layer

- Use cases describe what the app does in product terms: sign in, create a study set, generate a brief, start a chat with context, mark a session done, request an export, and so on.
- Domain rules that apply on the device are kept here, but the server remains authoritative for identity, entitlements, usage, and limits.

### 3.3 Data layer

- Repositories coordinate local cache and network.
- A local cache keeps saved conversations and study sets readable offline.
- The network client talks only to the backend API described in `API_CONTRACT.md`.

### 3.4 Platform and security layer

- Token storage, secure preferences, file access, notification permission, and Keystore usage live in a small platform boundary.
- No provider keys, API keys, or server secrets appear here or anywhere else in the app.

## 4. Navigation model

The MVP has four main destinations.

1. **Study** — study sets, exam countdown, progress, last activity, and the entry points for brief, practice, plan, and reminders. Documents and notes are attached from here.
2. **Chats** — conversation list and streaming chat with user-controlled context.
3. **Usage** — server-authoritative plan, period, reset time, requests used, input/output tokens, and remaining allowance.
4. **Settings** — language, theme, account and data correction, data access and export, provider data-processing notice, delete controls, about/licenses, and sign out.

Deep links into a study set or conversation are supported where the workflow needs them, but the MVP does not build a broad deep-linking surface just because it can.

Documents are not a top-level empty destination. They live where they are useful: attached to a study set or selected as chat context.

## 5. State model

UI state should be honest and local to the screen or feature. The app should not pretend a generation succeeded when only partial output exists.

Key principles:

- Loading states disable the relevant action and show progress.
- Empty states are helpful, not decorative.
- Errors are localized, actionable, and announced to accessibility services.
- Offline state is explicit for actions that need the network.
- Partial streaming output is shown as partial, with an "incomplete" label where the contract requires it.
- Limits and cap states are explained with a next step, not with a fake retry loop.

## 6. Local cache

Room is used to cache read-only content that must survive offline.

Cached content includes:

- Saved conversations and messages for offline reading.
- Saved study sets, briefs, practice content, and plans where applicable for offline reading.

Cache rules:

- Cache is a view of server-owned data, not the authority.
- The app refreshes from the server when online and shows the latest settled state.
- Cache does not make generation, upload, or account changes work offline.
- Cache does not store provider API keys, tokens beyond what is needed, or other secrets.

This is an offline-read, online-write model. Full bidirectional sync is not built for the MVP.

## 7. Networking and contract adherence

The Android app uses a typed API client that maps directly to `API_CONTRACT.md`.

Responsibilities:

- Auth transport with the access token.
- Streaming chat over SSE.
- Upload flow with progress and resume/restart handling.
- Job status polling or refresh for asynchronous generation where the contract uses it.
- Usage refresh after AI actions.
- Error mapping from contract error codes to localized UI states.

The client does not invent its own entitlement, usage, or limit logic. It reflects what the server says.

## 8. Token and session handling on the device

- Access tokens are short-lived and held in memory for the active session.
- Refresh tokens are stored in Keystore-backed app storage.
- Session renewal is attempted silently when needed.
- If renewal fails, the app returns to sign-in with a short "session expired" notice.
- Sign out clears local tokens and cached private data.

The app never writes provider API keys, server secrets, passwords, or full request payloads to local storage, logs, or error surfaces.

## 9. Streaming chat on the device

Chat streaming is a first-class UX path.

- The composer shows selected context as removable chips before send.
- Before the first send that includes selected content, the app shows the provider data-processing notice in the user's language and continues only after acknowledgment (`PRIV-04`).
- During streaming, the input stays reachable, progress is visible, and auto-scroll respects the user's scroll position.
- Stop produces a partial message saved with an "incomplete" label.
- Network loss mid-stream saves partial output as incomplete with a retry action. Retry is idempotent per user message and does not duplicate the user message or double usage.

The app does not create a fake complete answer when only partial output exists.

## 10. Context selection on the device

Context selection is explicit and visible.

- The composer shows what will be included before send.
- Selected documents or notes appear as removable chips.
- If selected context exceeds the allowed budget, the app blocks the send and shows how to remove items.
- Only selected items are sent. Unselected items are never sent.

The app can also show a context preview or summary where the contract supports it, so the user can see what is being sent before the request leaves the device.

## 11. Accessibility

Accessibility is built in, not patched later.

Targets from Phase 0 non-functional requirements:

- Text contrast at least 4.5:1.
- Touch targets at least 48 dp.
- TalkBack labels for all controls.
- Font scale support up to 200%.
- No color-only status.
- Respect for reduced motion.

Error states should be announced to TalkBack and focus should move to the error summary when appropriate.

## 12. Localization

Both languages are part of the architecture.

- All user-facing text is in string resources. No hardcoded strings in UI code.
- Date, time, number, and currency use locale formats.
- Language choice is saved immediately and can be changed in Settings.
- Both Bahasa Indonesia and English are checked on every screen during development.

Existing AI content stays in its original language when the UI language changes. The app does not re-translate stored AI output just because the UI changed.

## 13. Offline behavior

Offline behavior is explicit and limited.

Read offline:
- Saved conversations and messages.
- Saved study sets, briefs, practice content, and plans where cached.

Not available offline:
- Sign-up, sign-in renewal that needs the server, and account actions that need the server.
- Document upload and processing.
- Generation, streaming chat, and usage refresh that need the server.

When offline, the app shows saved content where available and disables network-dependent actions with an explanation and a retry option.

## 14. Local reminders

Local reminders follow `STUDY-06` and `WF-05`.

- A reminder is scheduled per session or per study set, at the user's chosen local time.
- Notification permission is requested only when the first reminder is set, with context.
- If permission is denied, in-app reminder text stays visible and the workflow is not blocked.
- Reminders survive reboot and timezone change through the platform alarm and scheduling mechanisms.

The app does not build server push notifications in the MVP.

## 15. File and upload handling on the device

Upload is a user action with honest progress.

- The file picker allows PDF, TXT, and Markdown only, and shows limits.
- Upload shows progress.
- If the app is killed during upload, the upload resumes or restarts with clear status.
- Duplicate uploads are allowed but the list shows distinct entries.
- Wrong types disguised by extension, zero-byte files, or untrusted content are rejected by the server; the app reflects the server result.

The app does not trust file extensions alone and does not claim a document is ready unless the server says so.

## 16. Error handling principles

- Errors are mapped from contract error codes to localized, actionable messages.
- Retry is offered when safe.
- Retry after a streamed message is idempotent and does not duplicate the user message or usage.
- Limit and cap states explain the reason and next step.
- Generic provider errors are normalized; stack traces and raw provider internals are not shown unless useful.
- Session expiry during an action saves partial state where possible and returns the user to a safe place.

## 17. Diagram: Android application shape

```
[Azure/AWS/GCP/PaaS] (backend, AI gateway, provider)
        |
        v
[AXIOMIES Android app]
   +---------------------------------------------+
   | Presentation                                 |
   |  Study | Chats | Usage | Settings           |
   |  Compose screens + ViewModels               |
   +---------------------------------------------+
   | Use cases / domain                           |
   |  Sign in, create study set, generate brief, |
   |  chat with context, practice, plan, export, |
   |  reminders, deletion, correction            |
   +---------------------------------------------+
   | Data                                        |
   |  Repositories, Room cache, typed API client |
   +---------------------------------------------+
   | Platform & security                         |
   |  Keystore-backed token storage,            |
   |  secure preferences, file pickers,         |
   |  notification permission, local alarms     |
   +---------------------------------------------+
   | No provider keys anywhere in the app        |
```

This diagram matches the text above. It is a container view, not a decorative form.

## 18. Non-goals for the Android architecture in Phase 1

- A custom launcher, widgets, shortcuts, or share targets.
- Web, desktop, or iOS clients.
- Server push notifications.
- Offline-first bidirectional sync.
- BYOK or consumer subscription passthrough.
- Rich exports beyond what the backend provides for the PRIV-05 account export.
- An admin console on the device.

## 19. Open items affecting the Android architecture

- Exact dependency versions are pinned in implementation from official sources.
- The model allowlist and any per-plan model defaults come from the server and depend on OPEN-03.
- Entitlement values and limits come from the server; the Free plan values are not invented here.
- Data retention behavior on the device is aligned with the backend deletion model and OPEN-05, not invented here.
- The email-provider backend dependency affects only server-side flows; the app sees only auth outcomes.
