# AXIOMIES — Phase 1 Engineering Standards

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `ANDROID_ARCHITECTURE.md`, `BACKEND_ARCHITECTURE.md`, `AI_GATEWAY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `INFRASTRUCTURE_EVALUATION.md`, `API_CONTRACT.md`, `PHASE_1_STATUS.md`, `PRODUCT_DECISIONS.md`, `PROJECT_CHARTER.md`

This document proposes the engineering standards for the AXIOMIES closed beta. It answers P1.8: how the repository is organized, how branches and commits work, how code is formatted and checked, how tests and CI are approached, how dependencies are managed, how releases are versioned, and how documentation and security review are handled.

These standards are written so the project can start implementation with a clear, reproducible, and reviewable workflow. They are proposed, not yet enforced by a live pipeline.

## 1. Repository structure

### 1.1 Top-level layout

A proposed layout:

- `docs/` for project documents, including `docs/phase-0/` and `docs/phase-1/`.
- `android/` for the Android application source.
- `backend/` for the backend service, worker, migrations, and API implementation.
- `infra/` or similar for deployment and environment configuration notes, kept lightweight until a provider is chosen.
- Root-level configuration files for formatting, linting, dependency management, and CI.

The exact folder names can be finalized in implementation. The principle is fixed: documents, Android code, backend code, and configuration each have a clear home.

### 1.2 Documents

- Phase 0 documents stay in `docs/phase-0/`.
- Phase 1 documents stay in `docs/phase-1/`.
- Project status lives in `docs/PROJECT_STATUS.md` at the root of `docs/`.
- When a new phase is approved, it gets its own `docs/phase-N/` folder.

### 1.3 Code ownership by area

- Android code owns the mobile client and its contract usage.
- Backend code owns the API, worker, gateway, database access, and infrastructure adapters.
- Shared contracts live in documents first, then in code through types, schemas, and tests.

## 2. Branch strategy

### 2.1 Short-lived focused branches

- Use short-lived branches for a single clear purpose.
- Branch names should explain the work, for example `phase-1/architecture-foundation`, `feat/study-set-creation`, `fix/document-upload-error-mapping`.
- Merge through review.

### 2.2 Main branch discipline

- `main` is not modified directly in practice.
- Changes reach `main` through reviewed pull requests.
- This matches Phase 0 practice and the directive.

### 2.3 Protected history

- No force-push.
- No history rewrite.
- This matches `A-05` and the directive.

### 2.4 Branch protection

- Branch protection on `main` is recommended for the owner to enable on the repository.
- Secret scanning and push protection are recommended for the owner to enable on the repository.

## 3. Commit conventions

### 3.1 Clear, atomic commits

- Each commit should do one clear thing.
- Commit messages should explain what and why, not just "update."

### 3.2 Conventional commit-style prefixes

A proposed convention:
- `feat:` for a new behavior or endpoint.
- `fix:` for a defect fix.
- `docs:` for documentation changes.
- `refactor:` for internal restructuring with no behavior change.
- `test:` for tests.
- `chore:` for tooling, configuration, or non-functional changes.

### 3.3 No secrets in commits

- No provider keys, credentials, passwords, tokens, or other secrets in commits, branches, or configuration files.
- Secret scanning and careful review are part of the workflow.

### 3.4 Pull request summaries

- Pull requests carry meaningful summaries: what changed, why, what is affected, and what is not changed.
- This is especially important for architecture, security, and privacy changes.

## 4. Code formatting and static analysis

### 4.1 Formatting

- Formatting is configured in the repository and applied consistently.
- The goal is review focus on logic and design, not style debates.

### 4.2 Linting and static analysis

- Linting and static analysis are configured and enforced when code exists.
- Warnings that indicate real risk should be treated seriously.
- Formatting-only changes should be separated from logic changes where practical.

### 4.3 Language-specific tooling

- Android: Kotlin and Jetpack Compose tooling with Compose-aware checks.
- Backend: Python tooling with formatting, linting, and type checking where the team adopts it.

Exact tool choices are implementation detail. The principle is that tooling is configured and used, not optional.

## 5. Testing strategy

### 5.1 Test layers

1. **Domain and accounting unit tests.** Rules for usage, entitlements, context limits, session behavior, deletion propagation, and similar logic.
2. **Backend integration tests.** Test database and fake provider for auth, documents, study generation, chat, usage, and limits.
3. **Contract tests.** API shape and error contract checks against `API_CONTRACT.md`.
4. **Android UI tests.** Compose UI tests for critical flows.
5. **Security tests.** Access control, limit bypass, upload handling, and prompt injection containment.

### 5.2 What tests are for

- Tests verify behavior, not just coverage numbers.
- Tests are especially important for authorization, usage, retries, streaming states, uploads, and deletion.
- Tests should be able to fail on a real defect, not on an arbitrary threshold alone.

### 5.3 Prompt injection tests

- Direct and indirect injection cases are run against the chatbot and context assembly before beta (`SECURITY_ARCHITECTURE.md`).
- Results are reviewed; they are not a decorative checkbox.

### 5.4 Security acceptance tests

- The measurable acceptance criteria in `SECURITY_ARCHITECTURE.md` are the basis for test cases and review checks.

### 5.5 Coverage as a guide, not a slogan

- Coverage can guide where tests are missing.
- Coverage alone is not a substitute for testing the risky paths.

## 6. CI pipeline

### 6.1 What CI should do before merge

- Run formatting and linting where configured.
- Run relevant automated tests when code exists.
- Run contract checks where they exist.
- Run secret and dependency hygiene checks where they exist.
- Block merging when required checks fail.

### 6.2 What CI should not claim

- CI does not claim application builds or tests pass when no application code exists.
- CI does not claim security is guaranteed by a green build.

### 6.3 Reproducibility

- Builds and checks should be reproducible from the repository and pinned dependencies.
- CI should not depend on hidden local state.

## 7. Dependency management

### 7.1 Pinned and verified dependencies

- Dependencies are pinned and verified against official sources (`/AIUNSLOP`).
- No unverified dependency version is treated as safe.
- The MVP does not adopt a dependency just because it is popular.

### 7.2 Lockfiles

- Dependency lockfiles are used for reproducible builds.
- Lockfiles are reviewed for unexpected changes.

### 7.3 Updates

- Dependency updates are reviewed before they land.
- Updates that affect security, API shape, or behavior get extra scrutiny.
- Unverified or surprising transitive dependencies are flagged.

### 7.4 Minimize dependencies

- Prefer fewer, well-understood dependencies.
- Do not add a dependency for a problem the project does not have yet.

## 8. Versioning

### 8.1 Backend API versioning

- The application API uses `/v1` for the MVP.
- Changes are additive under `/v1` where possible.
- Breaking changes require a new version or an owner-approved migration path.
- Deprecation is documented in the contract and communicated.

### 8.2 Android versioning

- The Android app uses a monotonic `versionCode` and a `versionName` that follows a clear scheme.
- Versioning supports release tracking and update distinction.

### 8.3 Release variants

- Debug and release variants are separate.
- Release builds are minified, not debuggable, and contain no test data (`PRODUCT_REQUIREMENTS.md`).

## 9. Documentation standards

### 9.1 Docs are part of the deliverable

- Architecture, decisions, contracts, and status are updated when decisions change.
- Documentation drift is treated as a defect.

### 9.2 Status labels

- Status uses clear labels: planned, proposed, implemented, tested, committed, merged, released, as appropriate.
- Status is honest about what has and has not happened.

### 9.3 Decision recording

- Decisions are recorded in `ARCHITECTURE_DECISIONS.md` and the product decisions register.
- New reversible decisions are added in the same pull request that relies on them when practical.
- Owner-owned decisions are not silently resolved.

### 9.4 Requirement traceability

- Phase 0 requirements are mapped to Phase 1 architecture where relevant.
- Traceability is maintained so a requirement is not silently dropped.

## 10. Security review requirements

### 10.1 When review happens

- Security review happens when the design is reviewed, not only when code exists.
- New endpoints and new AI-related behavior get security review.

### 10.2 What review checks

- Authorization and isolation.
- Error leakage and content in logs.
- Rate limits and spend cap behavior.
- Upload validation and untrusted-input handling.
- Prompt injection exposure and test results.
- Secret placement and dependency hygiene.

### 10.3 Pipeline hygiene

- Secret scanning and dependency review are part of the workflow.
- Required checks should include the hygiene that protects the repository.

### 10.4 Honest residual risk

- Security review should identify residual risk and the decisions or tests that address it.
- Residual risk is not hidden or renamed as "solved."

## 11. Accessibility and localization in engineering

- Accessibility and localization are engineering requirements, not later polish.
- String resources are used for all user-facing text.
- Both Bahasa Indonesia and English are checked on every screen during development.
- Accessibility targets from `PRODUCT_REQUIREMENTS.md` are treated as acceptance criteria for UI work.

## 12. Change control summary

- Start from the latest main.
- Use focused branches.
- Keep `main` unchanged except through reviewed merges.
- Preserve Phase 0 documents.
- Do not delete existing files.
- Do not implement application features in this phase.
- Do not create provider accounts, expose or request credentials, activate paid services, or spend money.
- Do not merge anything without explicit owner authorization.
- Documentation-only commits are permitted on the dedicated branch.

## 13. What these standards do not do

- They do not pick a CI provider, formatter, linter, test framework, or package manager for the team. They set the discipline; the team fills in the exact tools in implementation, verified from official sources.
- They do not invent coverage percentages as success criteria without scope.
- They do not pretend security review replaces threat modeling or testing.
- They do not authorize any provider, service, credential, or spend.

## 14. Consistency with the rest of the package

This document should be read together with:
- `ARCHITECTURE_OVERVIEW.md` for phase goals and constraints.
- `ARCHITECTURE_DECISIONS.md` for the decisions behind the structure.
- `ANDROID_ARCHITECTURE.md` and `BACKEND_ARCHITECTURE.md` for the systems being built.
- `API_CONTRACT.md` for the contract the code must honor.
- `SECURITY_ARCHITECTURE.md` for security acceptance criteria.
- `PHASE_1_STATUS.md` for current status and open items.

If any of these disagree, the disagreement is fixed in the package, not ignored.
