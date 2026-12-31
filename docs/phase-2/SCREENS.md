# AXIOMIES — Phase 2 Core Screens

**Status:** proposed screen specification  \
**Date:** 2026-12-31  \
**Related:** [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md), [API_CONTRACT.md](../phase-1/API_CONTRACT.md), [USER_WORKFLOWS.md](../phase-0/USER_WORKFLOWS.md)

The MVP has four main destinations: Study, Chats, Usage, Settings (`PD-12`). Documents are managed inside Study and Chat context.

**Build state:** Compose screen source is in `android/app/src/main/java/com/axiomies/app/ui/`. It was not compiled or viewed because this environment has no JDK, Gradle, or Android SDK. Accessibility and design review on real screens, and the V2 student concept test, are not done.

## 1. Screen list

| Screen | Purpose | Main API |
| --- | --- | --- |
| Sign up / verify / sign in / reset | Account access with honest errors and resend countdown | `/v1/auth/*` |
| Study (workspace) | List study sets with exam countdown, progress, last activity | `GET /v1/study/workspace` |
| Study set detail | Sources, AI brief, practice, plan sessions, reminders entry | `/v1/study-sets/{id}` and child routes |
| Chat list | Conversations newest first, empty state, rename, delete | `/v1/conversations` |
| Chat thread | Streaming reply, stop, retry, model choice, context chips | `/v1/conversations/{id}/messages` |
| Usage | Plan, period, reset time, requests and tokens, remaining allowance | `GET /v1/usage`, `GET /v1/plan` |
| Settings | Language, theme, account correction, export, provider notice, delete, sign out | `/v1/account/*` |

## 2. Signature study flow on screen

1. Study workspace -> "New study set": title, subject, exam date, attach sources.
2. Study set -> "Generate brief" (job with progress). Show the AI-generated label and source references.
3. Study set -> "Practice": reveal answer, then "Got it" or "Review".
4. Study set -> "Generate plan": sessions before the exam; edit, reschedule, mark done; progress is completed / total; 0 of 0 shows an empty state, not 100%.
5. Chat from the study set with the same sources selected as context chips. The first selected-content send shows the provider data-processing notice and continues only after acknowledgment.

## 3. Error and limit copy rules

- Per-user limit: state the reason, the reset time, and what still works (study content stays readable).
- Global AI unavailable: say AI is unavailable right now. Do not say the user reached a limit.
- Context over budget: block the send, name the selected context total, and let the user remove chips. Never truncate silently.
- Provider failure: keep partial output, mark it incomplete, and offer retry.
- Session expiry: renew once; if renewal fails, show a short session-expired notice and return to sign in without losing draft text.

## 4. Not done

- No device or emulator run exists.
- No screenshots exist.
- Student concept test V2 is skipped by owner choice on 2026-12-31 and recorded as not done.
