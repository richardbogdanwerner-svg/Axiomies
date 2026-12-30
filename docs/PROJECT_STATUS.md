# AXIOMIES — Project Status

**Last updated:** 2026-12-30  
**Current phase:** Phase 0 — final documentation closure, awaiting owner merge authorization  
**Current branch:** `docs/phase-0`  
**Latest verified commit on `main`:** `641c1cf3397a9bc2b21f974f1054fb44423e93c5` (empty tree, unchanged)  
**Pull request:** PR #1 from `docs/phase-0` to `main` — open, not merged

## 1. Repository audit

| Item | State |
| --- | --- |
| Repository | `richardbogdanwerner-svg/Axiomies`, public, default branch `main` |
| Contents on `main` | None (empty tree) |
| History on `main` | Initial commit `f82ef46`, then `641c1cf` removed the generated README |
| Existing documentation | None before Phase 0 |
| Existing code and tests | None |
| CI configuration | None |
| License | None |
| Branch protection | Disabled on `main` |
| Secret scanning | Disabled |
| Open pull requests | PR #1 open for Phase 0 review; not merged |

No existing work was deleted or overwritten in Phase 0. The seven Phase 0 documents are the first project content. `main` is unchanged at `641c1cf`.

## 2. Phase 0 deliverables

| Deliverable | Status |
| --- | --- |
| [PROJECT_CHARTER.md](phase-0/PROJECT_CHARTER.md) | Committed on `docs/phase-0` (`b986619`; revised in `de4e723`; corrected in `98e9768`; closure in `0ddd80c`) |
| [PRODUCT_DECISIONS.md](phase-0/PRODUCT_DECISIONS.md) | Committed on `docs/phase-0` (`b986619`; revised in `6c5c03b`; corrected in `98e9768`; closure in `0ddd80c`) |
| [PRODUCT_REQUIREMENTS.md](phase-0/PRODUCT_REQUIREMENTS.md) | Committed on `docs/phase-0` (`a6671c5`; unchanged in revision 2; privacy closure in `43660ba`) |
| [MVP_SCOPE.md](phase-0/MVP_SCOPE.md) | Committed on `docs/phase-0` (`a6671c5`; revised in `de4e723`; closure in `f71888e`) |
| [USER_WORKFLOWS.md](phase-0/USER_WORKFLOWS.md) | Committed on `docs/phase-0` (`db6d0c3`; unchanged in revision 2; closure in `f71888e`) |
| [STUDENT_VALIDATION_PLAN.md](phase-0/STUDENT_VALIDATION_PLAN.md) | Added on `docs/phase-0` (`ddec1ec`; corrected in `4e233ca`; closure in `6eb891d`) |
| [AI_PROVIDER_EVALUATION.md](phase-0/AI_PROVIDER_EVALUATION.md) | Added on `docs/phase-0` (`7ce53ed`; corrected in `12ea348`; closure in `810de63`) |
| PROJECT_STATUS.md | Committed on `docs/phase-0` (`db6d0c3`, `6e13b1e`; revised in `5c03aaf`; corrected in `98e9768`; closure in the final status commit and follow-up commits) |

**Not yet done:** owner approval of the revised Phase 0 package; merge of `docs/phase-0` into `main`; branch protection; secret scanning. PR #1 remains open and unmerged.

## 3. Verified results

| Check | Result |
| --- | --- |
| Application build | Not applicable — no application code exists |
| Automated tests | Not applicable — no code or test setup exists |
| CI | Not configured |
| Documentation consistency check — revision 1 (2026-12-29) | Passed — exit 0, no errors |
| Documentation consistency check — revision 2 (2026-12-30) | Passed — exit 0, no errors. Checked 8 files (7 Phase 0 documents plus PROJECT_STATUS): files non-empty, relative links resolve, A/PD/OPEN/AS IDs defined, no old provider-lock language, validation plan states no findings, blocker wording present. Remote branch files matched local copies (SHA-256). Result recorded after status commit `5c03aaf`. |
| Documentation consistency check — revision 2 correction (2026-12-30) | Passed — exit 0, no errors. Checked 8 files (7 Phase 0 documents plus PROJECT_STATUS): files non-empty, relative links resolve, A/PD/OPEN/AS IDs defined, provider wording recommendation-only with same bilingual evaluation on both providers, validation sample sizes fixed (V0 10, V2 5) with unchanged thresholds and incomplete-sample handling, blockers present. Remote branch files matched local copies (SHA-256). Result recorded after correction commits `4e233ca`, `12ea348`, `98e9768`, and the correction status commit. |
| Documentation consistency check — final closure (2026-12-30) | Passed — exit 0, no errors. Checked 8 files: files non-empty, relative links resolve, A/PD/OPEN/AS IDs defined, PRIV-01 to PRIV-07 defined and referenced, evaluation-only and production provider approval wording separated, fixed sample sizes and thresholds unchanged, V1 probe denominator clarified, V2 task-level pass/fail criteria present, recruitment diversity monitoring present without representativeness claims, privacy, backup, secret, disclosure, and data-rights workflows present. Remote branch files matched local copies (SHA-256). Result recorded after closure commits `810de63`, `0ddd80c`, `43660ba`, `f71888e`, `6eb891d`, and this final status commit. |
| Provider documentation verification (2026-12-30) | Official OpenAI and Anthropic pages checked; sources, prices, and dates recorded in [AI_PROVIDER_EVALUATION.md](phase-0/AI_PROVIDER_EVALUATION.md) |
| Student validation | Not started — no interviews, participants, or findings |

No application testing has been run or is claimed.

## 4. Work state

| Work | State |
| --- | --- |
| Repository inspection and audit | Done |
| Phase 0 revision 1 | Committed on `docs/phase-0`; reviewed by owner on 2026-12-30 with requested revisions |
| Phase 0 revision 2 | Provider evaluation, student validation plan, OPEN decision triage, and charter/scope/status updates committed on `docs/phase-0`; passed owner review in principle on 2026-12-30 |
| Phase 0 correction | Validation sample sizes fixed (V0 10 completed interviews, V2 5 completed participants); provider recommendation wording clarified |
| Phase 0 final documentation closure | Independent review findings addressed in documentation: evaluation-only versus production provider approval, privacy and data-rights requirements, V2 task-level criteria, V1 material-format measurement, recruitment diversity monitoring; awaiting owner merge authorization |
| PR #1 | Open, not merged; updated by the revision, correction, and closure commits; description updated for final closure |
| Phase 1 architecture | Planned — not started |
| Application code | Not started |

## 5. Known issues and risks

1. **No student validation yet.** The exam-preparation thesis and assumptions AS-01 to AS-06 are unproven. [STUDENT_VALIDATION_PLAN.md](phase-0/STUDENT_VALIDATION_PLAN.md) defines discovery interviews, a material-format probe, a prototype test, and beta measurement, but none has started. No findings exist.
2. **Scanned PDFs may be common.** OCR is excluded from the MVP. The validation plan measures scan/photo-only materials; if they dominate, OCR priority must be reviewed.
3. **Provider not selected; single provider at launch.** [AI_PROVIDER_EVALUATION.md](phase-0/AI_PROVIDER_EVALUATION.md) recommends Anthropic Claude API as the preferred candidate for the first provider, with OpenAI API as a credible alternative. This is a recommendation only (OPEN-03); published Global-MMLU data does not prove Anthropic is superior to OpenAI, and Global-MMLU is not an educational explanation benchmark. Both providers must undergo the same bilingual AXIOMIES evaluation before production selection. Evaluation-only access for both providers is a separate limited owner authorization under OPEN-03 and approves no production provider. No account, key, evaluation access, or spend is authorized. One provider means an outage blocks AI features.
4. **Provider pricing and cost are unvalidated.** List prices were checked on 2026-12-30 for both providers and must be re-verified before spending. No AXIOMIES quality or token-cost evaluation has run. Plan packaging and prices remain OPEN-01.
5. **Provider retention is not zero by default.** Standard terms for both providers allow up to 30-day retention for abuse or safety review; ZDR needs approval or eligibility. The privacy policy and in-app disclosures must explain this (OPEN-04, OPEN-05, PRIV-04).
6. **Public repository.** Planning documents are public. Never commit secrets, personal data, raw interview notes, or recordings.
7. **No branch protection on `main`.** Recommend the owner enables protection (PR required, no force push) and secret scanning once Phase 0 merges.

## 6. Security concerns

No application code exists, so there is no runtime attack surface yet. Repository-level gaps: secret scanning and push protection are disabled; Dependabot is not configured. No secrets are present in the repository. Provider terms, DPA, sub-processors, and retention settings need review before any production AI use. Research for OPEN-03 used public documentation only; no provider account or API key was created.

## 7. Decisions requiring owner approval

See [PRODUCT_DECISIONS.md](phase-0/PRODUCT_DECISIONS.md), section 3, OPEN-01 to OPEN-11.

**Phase 1 architecture blockers:**

- **OPEN-05** (data retention) must be approved before Phase 1 architecture sign-off.
- **OPEN-06** (hosting provider, region, budget) must be approved before Phase 1 architecture sign-off. No paid service is activated before approval.

**Not a Phase 1 blocker, but required for Phase 3 and spending:**

- **OPEN-03** (first AI provider, evaluation-only access, account owner, key custody, spend cap, data terms) does not block the provider-neutral AI Gateway contract. It blocks Phase 3 implementation and any provider account, credential, or spending. The recommendation is Anthropic Claude API as the preferred candidate for the first provider, with Claude Sonnet 5.6 as default candidate and Claude Haiku 5.5 as economy candidate. This is a recommendation only; published benchmarks do not establish superiority, and both providers must undergo the same bilingual AXIOMIES evaluation before production provider selection. Evaluation-only access for both providers is a separate limited owner authorization under OPEN-03 and approves no production provider. Final production provider choice, account ownership, credential authorization, hard monthly spend cap, and production data-processing terms remain pending explicit owner approval.

**Later implementation gates:**

- OPEN-07 (auth/email provider): Phase 3 account implementation and email provider activation.
- OPEN-01 and OPEN-02 (prices, payments): Phase 6 and public launch.
- OPEN-04 (legal basis, age, privacy policy, terms): any external beta user (Phase 8) and public launch.
- OPEN-08 (license): before external contributions.
- OPEN-09 (beta distribution, signing keys): Phase 8 beta release.
- OPEN-10 (BYOK): deferred post-MVP.
- OPEN-11 (trademark): before public marketing and public launch.

Phase 1 can start after the owner approves this revised Phase 0 package. The owner may decide OPEN-05 and OPEN-06 in parallel; architecture sign-off waits for both.

## 8. Next recommended task

1. Owner reviews the final documentation closure and revised Phase 0 package, then authorizes merge of PR #1 or requests changes. Do not merge PR #1 without explicit owner authorization.
2. Owner decides OPEN-05 and OPEN-06 before Phase 1 architecture sign-off. OPEN-03 and other OPEN items can remain pending for their later gates.
3. After approval, start Phase 1: verify stable dependency versions from official sources, then write architecture, data model, API contract, AI Gateway contract, security model, testing plan, and CI/CD plan. No application code starts until architecture is reviewed.
4. With owner approval of the validation plan and recruitment inputs, run V0 discovery interviews and the V1 material-format probe in parallel with Phase 1. Do not contact participants or offer incentives before owner approval.
5. Before the Phase 3 evaluation, owner decides OPEN-03 evaluation-only access and capped budget for both providers. Production provider selection and production credentials remain a later OPEN-03 approval after the bilingual evaluation.
