# AXIOMIES — Project Status

**Last updated:** 2026-12-29  
**Current phase:** Phase 0 — Product re-establishment (documents complete; owner review pending)  
**Current branch:** `docs/phase-0`  
**Latest verified commit on `main`:** `641c1cf3397a9bc2b21f974f1054fb44423e93c5` (empty tree)

## 1. Repository audit

| Item | State |
| --- | --- |
| Repository | `richardbogdanwerner-svg/Axiomies`, public, default branch `main` |
| Contents on `main` | None (empty tree) |
| History on `main` | Initial commit `f82ef46`, then `641c1cf` removed the generated README |
| Existing documentation | None |
| Existing code and tests | None |
| CI configuration | None |
| License | None |
| Branch protection | Disabled on `main` |
| Secret scanning | Disabled |
| Open issues / pull requests | None before this branch |

No existing work was deleted or overwritten in Phase 0. The six Phase 0 documents are the first project content.

## 2. Phase 0 deliverables

| Deliverable | Status |
| --- | --- |
| [PROJECT_CHARTER.md](phase-0/PROJECT_CHARTER.md) | Committed on `docs/phase-0` (`b986619`) |
| [PRODUCT_DECISIONS.md](phase-0/PRODUCT_DECISIONS.md) | Committed on `docs/phase-0` (`b986619`) |
| [PRODUCT_REQUIREMENTS.md](phase-0/PRODUCT_REQUIREMENTS.md) | Committed on `docs/phase-0` (`a6671c5`) |
| [MVP_SCOPE.md](phase-0/MVP_SCOPE.md) | Committed on `docs/phase-0` (`a6671c5`) |
| [USER_WORKFLOWS.md](phase-0/USER_WORKFLOWS.md) | Committed on `docs/phase-0` (`db6d0c3`) |
| PROJECT_STATUS.md | Committed on `docs/phase-0` (`db6d0c3`), updated by the commit that records this check |

**Not yet done:** owner review; merge of `docs/phase-0` into `main`; branch protection; secret scanning.

## 3. Verified results

| Check | Result |
| --- | --- |
| Application build | Not applicable — no application code exists |
| Automated tests | Not applicable — no code or test setup exists |
| CI | Not configured |
| Documentation consistency check | Passed on 2026-12-29 on files at `db6d0c3`: six required files exist and are non-empty; relative links resolve; all referenced PD, OPEN, and AS IDs are defined; key facts match across documents (Free-only beta, 18+ beta, OCR excluded, no fake purchase, server-authoritative limits, tagline, four navigation destinations). |

## 4. Work state

| Work | State |
| --- | --- |
| Repository inspection and audit | Done |
| Phase 0 documents | Written, committed on `docs/phase-0`, consistency checked; awaiting owner review |
| Phase 1 architecture | Planned — not started |
| Application code | Not started |

## 5. Known issues and risks

1. **No user research yet.** The exam-preparation thesis rests on assumptions AS-01 to AS-06 in MVP_SCOPE. Beta must test them.
2. **Scanned PDFs may be common.** OCR is excluded from the MVP, so the beta must measure rejection of image-only PDFs.
3. **Single provider at launch.** Multi-provider is architectural only in the MVP. Provider outage means AI features are unavailable.
4. **Cost and pricing unvalidated.** Pricing and plan packaging are OPEN-01; provider pricing was checked on 2026-12-29 for OPEN-03 and must be re-verified before spending.
5. **Public repository.** Planning documents are public. Never commit secrets, personal data, or confidential financial terms.
6. **No branch protection on `main`.** Recommend owner enables protection (PR required, no force push) and secret scanning once Phase 0 merges.

## 6. Security concerns

No application code exists, so there is no runtime attack surface yet. Repository-level gaps: secret scanning and push protection are disabled; Dependabot is not configured. No secrets are present in the repository. Security review begins with architecture in Phase 1.

## 7. Decisions requiring owner approval

See [PRODUCT_DECISIONS.md](phase-0/PRODUCT_DECISIONS.md), section 3, OPEN-01 to OPEN-11:

- OPEN-03 (first AI provider, account, spend cap) blocks Phase 3.
- OPEN-07 (auth method, email provider) blocks auth implementation.
- OPEN-05 (retention) and OPEN-06 (hosting region/budget) shape Phase 1 design.
- OPEN-04 (age/legal) blocks external beta users, not earlier development.
- OPEN-01, OPEN-02, OPEN-09 block Phase 6 and beta release.

Routine Phase 1 architecture work can start after Phase 0 owner review without resolving all eleven items, except where a decision changes the design.

## 8. Next recommended task

1. Owner reviews the six documents and approves or changes OPEN items that affect Phase 1.
2. Owner authorizes merge of `docs/phase-0` to `main`.
3. Phase 1 starts: verify stable dependency versions from official sources, then write architecture, data model, API contract, AI Gateway contract, security model, testing plan, and CI/CD plan (no application code until architecture is reviewed).
