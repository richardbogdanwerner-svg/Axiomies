# AXIOMIES — Project Status

**Last updated:** 2026-12-31  \
**Current phase:** Phases 2 to 8 implementation in progress; beta not ready  \
**Repository:** `richardbogdanwerner-svg/Axiomies`, default branch `main`

## 1. Current state

| Phase | State |
| --- | --- |
| 0 | Phase 0 documentation merged into `main` through PR #1 (2026-12-30) |
| 1 | Architecture package signed off by owner and merged into `main` through PR #2 at `62d7b218914dd787d940b3444aac9276287ac4a1` (2026-12-31) |
| 2 | Design system and screen specifications written; Compose source added; not built or reviewed on a device |
| 3 | Backend AI gateway, chat, auth, models, usage implemented and tested locally with a fake adapter; no real provider |
| 4 | Upload, text extraction, context selection, notes, search implemented and tested locally |
| 5 | Study workflow (sets, brief, practice, plan, sessions, progress) implemented and tested locally |
| 6 | Server-authoritative entitlements, limits, and global spend cap implemented and tested locally; no payments |
| 7 | Not built by scope; ecosystem and external integrations stay out of the MVP |
| 8 | Backend tests, CI workflow, and readiness docs exist; Android build, cloud deployment, legal, student tests, provider access, and release signing are not done |

Full detail: [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md). Beta gate checklist: [BETA_READINESS.md](phase-8/BETA_READINESS.md).

## 2. Owner decisions recorded on 2026-12-31

- **OPEN-05 resolved:** user content stays until deleted; purge within 30 days; backups 35 days; logs 30 days without content; audit metadata 90 days.
- **OPEN-06 resolved in direction:** Singapore region; service + worker, managed PostgreSQL, encrypted object storage, managed secrets; USD 100/month hard cap; vendor and price checked before any purchase. No purchase made.
- **OPEN-03 extended:** DeepSeek 4.1 is a third evaluation candidate with Anthropic and OpenAI. No provider selected; no account, key, evaluation access, or spend. DeepSeek official pricing and terms notes: [AI_PROVIDER_NOTES.md](phase-3/AI_PROVIDER_NOTES.md).
- **Student validation:** real student interviews and concept test V2 are skipped for now and marked not done. No results are invented.

Source record: [OWNER_DECISIONS_2026-12-31.md](decisions/OWNER_DECISIONS_2026-12-31.md).

## 3. Verified locally on 2026-12-31

- `cd backend && pytest -q`: **28 passed** against PostgreSQL 16.2 started locally by `pgserver`.
- No application test, build, or screenshot exists for Android; no claim is made that the app builds or runs.
- No real AI provider call was made. No cloud resource, account, credential, or spend was created.

## 4. Open items

- Android: confirm Gradle and SDK versions, compile, run on a device, accessibility review, connect to backend.
- Cloud and operations: choose vendor, deploy, managed secrets, encrypted backups with restore test, monitoring, purge job scheduling.
- OPEN-03: evaluation budget and evaluation-only access for Anthropic, OpenAI, and DeepSeek; later production provider, credentials, data terms, and spend cap.
- OPEN-04: legal basis, age policy, privacy policy, terms before any external beta user.
- OPEN-07: email provider.
- OPEN-01 / OPEN-02: Free plan limit confirmation, prices, payment channel.
- OPEN-09: Play closed testing and signing key custody.
- Student validation: V0/V1 discovery and probe, V2 concept test, beta measurement.
