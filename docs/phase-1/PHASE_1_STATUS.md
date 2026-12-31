# AXIOMIES — Phase 1 Status

**Last updated:** 2026-12-31  \
**Current phase:** Phase 1 — architecture and engineering foundation, proposed for owner review  \
**Current branch:** `phase-1/architecture-foundation`  \
**Branch head:** created from `main` at `89f0c66450c1a80619099637e8bf612da80d934b`; the initial package tip is `a956ee8dc5ae09ca07fa9dc69c91c1a347915870`, with review remediation commits after it on the same branch  \
**Repository baseline:** `richardbogdanwerner-svg/Axiomies`  \
**Pull request:** PR #2, draft and open, base `main`, head `phase-1/architecture-foundation`: https://github.com/richardbogdanwerner-svg/Axiomies/pull/2  \
**Merge status:** not merged; phase-1 branch exists, no Phase 1 code committed yet in this session beyond the documentation package

## 1. Purpose of this status file

This file records the Phase 1 documentation package status, the open owner decisions, the verification performed on the package, and the next steps. It is the running status for Phase 1, in the same spirit as `docs/PROJECT_STATUS.md` for Phase 0.

Phase 1 is currently a **proposed architecture package**, not an approved architecture and not any application code.

## 2. Repository and branch state

- Repository: `richardbogdanwerner-svg/Axiomies`, public, default branch `main`.
- `main` tip used for this branch: `89f0c66450c1a80619099637e8bf612da80d934b`.
- Branch created: `phase-1/architecture-foundation`.
- This branch is documentation-first. The package consists of 12 Markdown files under `docs/phase-1/`.
- No application code has been written or committed for Phase 1 in this session.
- No provider account, credential, cloud resource, domain, subscription, or spend has been created or activated.

## 3. Phase 1 deliverables created in this session

| File | Purpose |
| --- | --- |
| `docs/phase-1/ARCHITECTURE_OVERVIEW.md` | Phase 1 orientation, constraints, high-level shape, principles, and traceability |
| `docs/phase-1/ARCHITECTURE_DECISIONS.md` | Proposed decisions, alternatives, rejected options, and open items |
| `docs/phase-1/ANDROID_ARCHITECTURE.md` | Android application architecture for the MVP |
| `docs/phase-1/BACKEND_ARCHITECTURE.md` | Backend modular monolith, modules, request flow, auth, jobs, usage, limits, observability |
| `docs/phase-1/AI_GATEWAY_ARCHITECTURE.md` | Provider-independent AI gateway contract, adapters, streaming, retries, usage, cost, context |
| `docs/phase-1/DATABASE_ARCHITECTURE.md` | Data model, ownership, encryption, deletion propagation, retention boundaries, export, migrations |
| `docs/phase-1/SECURITY_ARCHITECTURE.md` | Security architecture with measurable acceptance criteria |
| `docs/phase-1/INFRASTRUCTURE_EVALUATION.md` | Hosting options compared, no provider or region selected |
| `docs/phase-1/API_CONTRACT.md` | API contract for app, backend, and gateway |
| `docs/phase-1/ENGINEERING_STANDARDS.md` | Repository, branches, commits, formatting, tests, CI, dependencies, versioning, docs, security review |
| `docs/phase-1/THREAT_MODEL.md` | Threat model with assets, actors, boundaries, threats, mitigations, residual risk |
| `docs/phase-1/PHASE_1_STATUS.md` | This file |

## 4. Open owner decisions that remain open

These decisions are not resolved in Phase 1. The architecture is designed to stay coherent without them, and to make later decisions local.

| Decision | Blocks Phase 1 architecture sign-off? | How Phase 1 handles it |
| --- | --- | --- |
| OPEN-03: first AI provider, evaluation-only access, account owner, key custody, spend cap, data terms | No for the contract; yes for Phase 3 implementation and any spend | Gateway contract stays provider-independent; no provider approved; evaluation-only access separated from production approval |
| OPEN-05: data retention, deletion, backups, logs | Yes | Data model and security design support configurable retention and deletion; no retention period invented |
| OPEN-06: hosting provider, region, and monthly infrastructure budget | Yes | Infrastructure evaluation compares options and recommends a shape, not a provider, region, or price; no cloud resource created |
| OPEN-04: legal basis, age, privacy policy, terms | No for architecture shape; yes for any external beta user and launch | Architecture designs for 18+ closed beta with deletion, consent, and disclosure records; does not draft legal documents |
| OPEN-07: auth and email provider | No | Auth and email sending designed behind interfaces; email provider not selected |
| OPEN-01 and OPEN-02: prices, plans, payments | No | Server-authoritative entitlements and limits designed; prices and payment collection not invented |
| OPEN-08: license | No | No license decision taken here |
| OPEN-09: beta distribution and signing keys | No | CI/CD plan leaves release signing owner-gated |
| OPEN-10: BYOK | No | Deferred; not part of MVP |
| OPEN-11: trademark/brand clearance | No | Noted for later; not decided here |

## 5. Phase 1 blockers for architecture sign-off

Only **OPEN-05** and **OPEN-06** block Phase 1 architecture sign-off.

Phase 1 can continue with design work that does not depend on those two decisions while the owner decides them. Architecture sign-off waits for both.

## 6. Consistency checks performed on the package

Before reporting this status, the package was checked for the following:

- All 12 required files exist under `docs/phase-1/`.
- Each file is non-empty.
- The package consistently says it is proposed, not approved.
- OPEN-03, OPEN-05, and OPEN-06 are not presented as approved.
- No provider, cloud resource, domain, credential, or spend is activated.
- The package maps Phase 0 requirements into the architecture.
- Security has measurable acceptance criteria.
- Diagrams match the written descriptions.
- The contract names agree across Android, backend, gateway, database, and security documents.
- No provider keys, credentials, or secrets are included.

A formal consistency script is planned as part of engineering standards; for this first package, the checks above were performed as document review and cross-file agreement checks. If any link, name, or decision boundary looks inconsistent, that is a defect to fix in the package, not a reason to publish the inconsistency.

### 6.1 Remediation review — 2026-12-31

A second review of the published package found and fixed these documentation defects on the same branch:

- `API_CONTRACT.md`, section 6: the document endpoints were out of order, `6.3 Get document` appeared twice, and the upload return value was placed under a stray heading. The section now reads `6.1 Upload`, `6.2 List documents`, `6.3 Get document`, `6.4 Delete document`, `6.5 Document preview and context`, with the upload return value under `6.1`.
- `ARCHITECTURE_OVERVIEW.md`: the deliverable count said "ten" while the list has twelve items; it now says "twelve". The misspelled review verdict now reads "READY FOR ARCHITECTURE REVIEW". The unsupported phrase "this directive" in the constraints table now points to `ADR-I3`, `ADR-I4`, and `/AIUNSLOP`.
- `ENGINEERING_STANDARDS.md`, section 2.4: stale wording said branch protection was to be enabled "once Phase 0 merges" and that secret scanning was to be enabled "once they are available". Both are already available on the repository and are now stated as recommendations for the owner to enable.

No architecture decision, contract behavior, security acceptance criterion, or open owner decision was changed by this remediation. The working-tree edit in `API_CONTRACT.md` that only added a stray heading was replaced by the full correction above and was never published as-is.

Re-check after remediation (local and remote): all 12 files present and non-empty; all requirement IDs referenced in `docs/phase-1/` exist in `docs/phase-0/`; all `AC-S1` to `AC-S32` criteria are defined once and referenced; section 6 headings are unique and in order; `OPEN-03`, `OPEN-05`, and `OPEN-06` are not presented as approved; no provider, cloud resource, or credential is activated; no secrets found.

Remote remediation commits before this status pass: `d627375` (status), `9999d0c` (engineering standards), `934138e` (overview), `710c8bf` (API contract), `668a38b` and `18279f6` (overview restoration).

### 6.2 Independent review pass 2 — 2026-12-31

A second review pass of the package, with automated cross-checks, found these additional documentation defects and fixed them on the same branch:

- `API_CONTRACT.md`, sections 4.5, 6.5, 8.3, 8.4, 8.6, 11.3, and 12.1: the provider-notice acknowledgment did not name the endpoint that stores it; document preview and context did not name the routes; brief, practice, and plan generation did not say whether they return a job or an immediate result, while `BACKEND_ARCHITECTURE.md` lists all three as background jobs; export download had no route; and section 12.1 still deferred asynchronous behavior to an undefined contract choice. The contract now names `PATCH /v1/account/preferences`, `GET /v1/documents/{id}`, and `POST /v1/context/preview`, states that brief, practice, and plan generation return a job identifier polled through `GET /v1/jobs/{job_id}`, adds `GET /v1/account/export/{job_id}/download`, and lists the generation jobs explicitly.
- `ENGINEERING_STANDARDS.md`, sections 2.2 and 2.3: removed two references to an undefined "directive" and pointed to `A-05` instead.

Cross-checks run on the full package:

- All 46 requirement IDs in `docs/phase-0/PRODUCT_REQUIREMENTS.md` are referenced in `docs/phase-1/`.
- Every `AC-S1` to `AC-S32` criterion defined in `SECURITY_ARCHITECTURE.md` is referenced in `THREAT_MODEL.md`.
- Every requirement, decision, and assumption ID used in `docs/phase-1/` exists in `docs/phase-0/`.
- Section 6 headings are unique and in order; the generate, preview, export download, and provider-notice endpoints name their route.
- No secret patterns found; no open owner decision is presented as approved.

### 6.3 Review pass 3 — 2026-12-31

A final wording check of the package found two remaining references to an undefined "the directive" or "a directive" in `ARCHITECTURE_DECISIONS.md` (`ADR-I3` and `ADR-E2`). Both now say `Master Directive V2`, which is the term used in Phase 0. No decision, reason, alternative, or open item changed.

Re-check after remediation: all 12 files present and non-empty; relative links resolve; all internal section references resolve; no duplicate headings; no remaining "directive" reference outside this status history; no provider, cloud resource, or credential is activated; no secrets found.

Remote commit for the wording fix: `b47a981`.

## 7. What was deliberately not done

- No application code.
- No provider selection.
- No evaluation-only or production provider access created.
- No cloud resources, subscriptions, domains, or spend.
- No retention period invented.
- No hosting provider, region, or budget selected.
- No merge to `main`.
- No claim that builds or tests passed, because no application exists.

## 8. Risks and limitations of this package

- The package is proposed. It has not been reviewed or approved.
- Provider facts used here come from `AI_PROVIDER_EVALUATION.md`. They were verified on 2026-12-30 and should be re-verified before any spend or production use.
- Latency, cost, and legal fit for any specific region are evaluation questions, not conclusions.
- Prompt injection is mitigated and tested as a requirement, but not claimed solved.
- Residual risk is listed in `THREAT_MODEL.md` rather than hidden.

## 9. Recommended next steps

1. Owner and team review the Phase 1 package.
2. Owner decides OPEN-05 and OPEN-06 before architecture sign-off. OPEN-03 and other OPEN items can remain pending for their later gates.
3. If the package is approved as a shape, implementation planning can proceed in later phases: verify stable dependency versions from official sources, then implement Android, backend, gateway, database, and security pieces to match the contract.
4. Before Phase 3 evaluation, owner decides OPEN-03 evaluation-only access and capped budget for both providers. Production provider selection and production credentials remain a later OPEN-03 approval after the bilingual evaluation.
5. Before external beta users or launch, owner resolves OPEN-04, OPEN-07, OPEN-09, and the other later-gate decisions in their turn.

## 10. Verdict

**READY FOR ARCHITECTURE REVIEW**

The Phase 1 documentation package is complete enough to be reviewed as a coherent proposed architecture. It is not approved. It does not merge to `main`. It does not approve OPEN-03, OPEN-05, or OPEN-06. It does not create or spend anything.

If the owner approves the overall shape, the detailed files can support implementation planning in later phases. If the owner changes a core decision, this package changes first.
