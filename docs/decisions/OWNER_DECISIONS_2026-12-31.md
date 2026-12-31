# AXIOMIES — Owner Decisions, 2026-12-31

**Status:** recorded owner decisions  \
**Date:** 2026-12-31  \
**Related:** [PRODUCT_DECISIONS.md](../phase-0/PRODUCT_DECISIONS.md), [PHASE_1_STATUS.md](../phase-1/PHASE_1_STATUS.md), [IMPLEMENTATION_STATUS.md](../IMPLEMENTATION_STATUS.md)

The owner gave these answers on 2026-12-31. They record decisions; they do not create accounts, credentials, cloud resources, or spend.

## 1. OPEN-05 — data retention (resolved)

- User content (conversations, documents, notes, study sets) stays until the user deletes it.
- Hard purge within 30 days after deletion.
- Backups are kept 35 days.
- Logs are kept 30 days and contain no content.
- Audit metadata is kept 90 days.

These values replace the "no retention period fixed" state in the Phase 1 package. `backend/app/config.py` stores the same values.

## 2. OPEN-06 — hosting direction and budget (resolved in direction, no purchase)

- One small cloud region in Singapore for latency to Indonesia.
- Deployment shape: backend service + worker, managed PostgreSQL, encrypted object storage, managed secrets.
- Hard monthly infrastructure cap: **USD 100**.
- Vendor and price must be checked before any purchase. No cloud resource, subscription, domain, or spend was created.

## 3. OPEN-03 — AI provider direction (evaluation candidate set extended)

- **DeepSeek 4.1 is added as a third evaluation candidate**, together with Anthropic Claude API and OpenAI API.
- No production provider is selected. No account, API key, evaluation access, or spend was created.
- Official DeepSeek API facts were verified on 2026-12-31; see [AI_PROVIDER_NOTES.md](../phase-3/AI_PROVIDER_NOTES.md).
- The evaluation budget was not set by this answer. It stays unset, and the default global spend cap stays `0` (fail closed) until the owner sets it in writing.

## 4. Scope authorization

The owner authorized: sign off Phase 1, merge PR #2, then build Phases 2 to 8 in the repository with local tests. Limits that still apply:

- No real provider or cloud accounts, credentials, or spend.
- No public release.
- No merge or change that makes a paid or public commitment.
- Real student interviews and concept tests are skipped for now and marked as not done. No results are invented.

## 5. Sign-off and merge record

- Phase 1 package approved as the architecture baseline on 2026-12-31.
- PR #2 merged into `main` at `62d7b218914dd787d940b3444aac9276287ac4a1`.

## 6. Still open

- **OPEN-03 production selection, accounts, credentials, data terms, spend cap, evaluation budget.** Evaluation-only access for Anthropic, OpenAI, and DeepSeek is not active.
- **OPEN-04** legal basis, age, privacy policy, terms (needed before any external beta user).
- **OPEN-07** email provider (the code uses an in-memory test sender; no provider selected).
- **OPEN-01 / OPEN-02** prices and payments (Phase 6 code implements server-side limits only; no checkout).
- **OPEN-09** Play distribution and signing keys (no release built or signed).
- **Phase 2 student concept test (V2)** and **Phase 8 beta release**: not done.
