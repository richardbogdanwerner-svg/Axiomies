# AXIOMIES — User Workflows

**Status:** Phase 0 draft for owner review  
**Date:** 2026-12-29  
**Related:** [PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md), [MVP_SCOPE.md](MVP_SCOPE.md)

Each workflow lists what the user does, what the system must do, and how failures appear. No workflow may end in a silent failure, a dead button, or a fake success.

## WF-01 — First launch and account

**Goal:** get a new user into the app with the right language and a verified account.

1. User opens the app for the first time.
2. Language step: Bahasa Indonesia (default) or English. Saved locally immediately.
3. Brief onboarding (up to three steps): what AXIOMIES does, how materials and context work, what the Free beta includes. Skip is allowed.
4. Sign-up: email, password, password confirmation. Client validates format and strength; server validates again.
5. Verification: app asks for the email code. Resend is rate-limited and shows a countdown.
6. After verification, user lands on an empty Study workspace.

**States and failures**
- Loading: button shows progress and is disabled; no duplicate submit.
- Wrong code: inline error, field keeps focus, user can retry.
- Email already registered: tell the user to sign in or reset password. Do not reveal account existence on password reset.
- No network: keep entered form values; show retry.
- Verification email not received: resend option and a plain explanation; no dead end.

**Returning user:** sign in, or silent session restore if the refresh token is valid. If refresh fails, go to sign-in with a short "session expired" notice.

## WF-02 — Exam preparation (signature workflow)

**Goal:** from own materials to a plan the student can finish.

**Step 1 — Create study set**
1. From Study, tap "New study set".
2. Enter title, subject, optional exam date and time. Exam date must be in the future.
3. Add context: choose ready documents or saved notes, or upload a document now.
4. Save. Empty study set is allowed but generation is disabled until at least one ready source exists.

**Step 2 — Generate study brief**
1. Tap "Generate study brief". Show estimated wait and allow leaving the screen? If the job is server-side, show progress when returning. (Implementation choice is fixed in Phase 1; the user must not lose the request.)
2. Result: key concepts with short explanations and source references (document name, page or section when available), labeled as AI-generated.
3. User can regenerate after confirmation. Regeneration replaces the brief and warns that edited content may be lost; it uses usage allowance.
4. If there is not enough source text, explain why and suggest adding material. Do not invent a brief from an empty source.

**Step 3 — Practice**
1. Tap "Practice questions". System generates questions with answers and explanations.
2. User reveals an answer, self-marks "got it" or "review".
3. User can regenerate questions (confirmation and usage notice) and filter to "review" items.
4. If generation fails, previous questions remain intact.

**Step 4 — Study plan**
1. Tap "Generate plan". Requires an exam date and a brief (or ready sources as fallback with a clear notice).
2. Result: sessions with date, topic, duration, and done state, spread before the exam date.
3. User can add, edit, reschedule, or delete sessions. Invalid dates are blocked with a reason.
4. Regeneration requires confirmation and preserves nothing silently: warn that manual edits will be replaced.
5. If the exam is tomorrow, generate a realistic short plan. If the exam date is in the past (time passed), show "exam date passed" and offer to update the date.

**Step 5 — Reminders**
1. User sets a reminder time for a session or for the study set.
2. First reminder asks for notification permission with context. Denial keeps in-app reminder text visible and does not block the workflow.
3. Reminder fires at local time; reschedules after reboot and timezone change.

**Step 6 — Track progress**
1. User marks a session done. Progress updates as completed/total.
2. If all sessions are deleted, progress is shown as an empty plan, not 100%.
3. Optional from study set: "Ask AI" opens a chat with the study set's sources preselected and visible in the context chip.
4. User can save a useful answer as a note linked to the study set.

**Failure states**
- AI request fails: keep user edits and existing results; show error with retry.
- Allowance reached: block the action before sending, show reset time and plan details; no retry loop.
- Server job interrupted: status is recoverable; never show completed when only partial output exists.
- Offline: saved brief, questions, and plan are readable; generation and reminders editing that need server are disabled with explanation.

## WF-03 — Chat with user-controlled context

1. From Chats, start a new conversation.
2. Model picker shows allowed models from the server, default preselected.
3. Composer has a context control: add documents or saved notes. Selected items appear as removable chips.
4. Before send, the app shows a context summary (selected item count and approximate budget where available). On the first request that sends selected content, show the PRIV-04 provider data-processing notice in the user's language; send continues only after the user acknowledges it. The notice is also available in Settings.
5. Send. User message appears immediately; stream starts. Stop button replaces send while streaming.
6. On completion, answer is saved. Conversation title is set from the first message if not set.
7. Usage is settled server-side; the usage screen shows the updated numbers after refresh.

**States and failures**
- Empty conversation: short prompt suggestions tied to studying, not decorative cards.
- Streaming: visible progress, no layout jumps that move the input out of reach; auto-scroll pauses when the user scrolls up.
- Stop: partial answer saved with an "incomplete" label; usage reflects delivered tokens.
- Network loss mid-stream: partial answer saved as incomplete with a retry action. Retry sends one idempotent request for the same message; no duplicate user message.
- Context too long: block before sending; highlight how to remove items; never silently drop context.
- Provider error or timeout: localized message, retry when safe, keep user message. Do not show raw provider errors.
- Limit reached: composer explains the limit and next reset; server also rejects the request.
- Session expired during streaming: save partial state, refresh session, let user retry; do not lose the message.

## WF-04 — Documents

1. User adds a document from Study, a study set, or the chat context picker.
2. Picker allows PDF, TXT, MD and shows limits. Upload shows progress.
3. Processing status is visible: queued, processing, ready, failed.
4. Ready: preview text and character count; can add to context.
5. Failed: plain reason (unsupported type, too large, no text layer, corrupted, server error). Retry only when the failure is retryable.
6. User can delete a document with confirmation. Study sets that referenced it show "source unavailable" and generation warns before running without it.

**Edge states**
- Duplicate upload: allowed, but the list shows the newest and distinct entries; no silent overwrite.
- Zero-byte file or wrong type disguised by extension: rejected after content check.
- Very long document: chunked server-side; user sees that only relevant sections are used when the document exceeds the input budget.
- App killed during upload: upload resumes or restarts with clear status; no orphan "ready" entry.

## WF-05 — Saved notes

1. On an assistant message, tap Save. Choose a study set or Saved.
2. Note opens for optional title/body edit. Saved note appears in the study set or Saved list.
3. Notes can be written from scratch, edited, and deleted.
4. Notes can be attached as chat context from the composer, with the same chip and budget behavior as documents.
5. Deleting a note removes it from context automatically. Existing chats keep their message history and show the note as no longer available if referenced.

## WF-06 — History management

1. Chats list shows newest first with title and last message preview.
2. Open restores messages, including incomplete markers.
3. Rename inline with empty-title rejection.
4. Delete asks for confirmation naming the conversation; after delete, list updates and next conversation is shown or empty state.
5. Load more appears when more pages exist. Offline shows saved list and an offline notice; new chat disabled.

## WF-07 — Usage and plan

1. Usage screen loads from server: plan, period, resets at, requests used, input and output tokens, remaining allowance.
2. If loading fails, show error with retry; never show guessed balances.
3. Plan screen loads current plan and available plans from server. Beta: Free only; no purchase button that pretends to work.

## WF-08 — Settings and deletion

1. Language: switches UI immediately and saves. Existing AI content stays in its original language.
2. Theme: system, light, or dark; saved locally; no flash of wrong theme on launch.
3. Account: shows email and plan. The user can correct the email address after password re-entry and email verification.
4. Data access and export: the user requests an export of account data, sees progress or completion, and downloads it only after authentication. If the export fails, show an error and keep all data unchanged.
5. Provider data-processing notice: the user can review the PRIV-04 notice again in Settings.
6. Delete conversation, document, note, or study set: confirm exactly what is removed and what is kept.
7. Delete account: requires password re-entry and explicit confirmation. On success, local data is wiped and app returns to onboarding. On failure, nothing is partially deleted silently; show the error and keep the account.
8. Sign out: clears local tokens and cached private data, returns to sign-in.

## WF-09 — Cross-cutting failure behavior

| Situation | Required behavior |
| --- | --- |
| No network at launch | Show saved content where available; actions that need network are disabled with an explanation; offer retry. |
| Provider outage | Normalized "service unavailable" message; retry offered; never show stack traces or provider names unless useful. |
| Usage limit reached | Server is the authority. Client shows reset time; no optimistic bypass. |
| Global spend cap reached | AI actions return a service-unavailable state with honest copy (not "you reached your limit" if the user did not). Study content remains readable. |
| Stale session | Refresh once silently; on failure return to sign-in preserving unsaved text where possible. |
| App backgrounded mid-generation | Stream state is recoverable from the server or marked incomplete; no duplicate charges on retry. |
| Accessibility focus | Errors are announced to TalkBack and focus moves to the error summary. |
