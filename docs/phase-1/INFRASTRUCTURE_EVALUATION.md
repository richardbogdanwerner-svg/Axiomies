# AXIOMIES — Phase 1 Infrastructure Evaluation

**Status:** proposed evaluation, no provider or region selected  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `BACKEND_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `API_CONTRACT.md`, `ENGINEERING_STANDARDS.md`, `PRODUCT_DECISIONS.md`

This document compares realistic hosting options for the AXIOMIES closed beta. It answers P1.7: where the backend and data could run, what the trade-offs are, and what the owner should weigh. It does **not** select a hosting provider, region, or monthly budget. That is OPEN-06. It also does **not** create cloud resources, activate subscriptions, purchase domains, or spend money.

The evaluation keeps the deployment shape simple: one backend service, one worker, managed PostgreSQL, encrypted object storage, managed secrets, and a transactional email provider behind an interface. Singapore is kept as a candidate region for latency to Indonesia, not as a decision.

## 1. What the infrastructure must support

1. **The backend shape from `BACKEND_ARCHITECTURE.md`.** A small backend service, a worker process, PostgreSQL, encrypted object storage, and managed secrets.
2. **Security requirements from `SECURITY_ARCHITECTURE.md` and `PRIV-01` to `PRIV-03`.** TLS, encryption at rest, encrypted backups with restore testing, and least-privilege secret access.
3. **Operational needs from `OPS-01` and `OPS-02`.** Health checks, structured logs, correlation IDs, limit enforcement, and cost/spend control.
4. **Data-handling needs from `DATABASE_ARCHITECTURE.md`.** User isolation, deletion propagation, retention configurability, export jobs, and migrations.
5. **Latency and data-protection considerations for students in Indonesia.** Not a proven latency result; a candidate region to evaluate.
6. **A budget that the owner can approve before any paid service starts.** No invented monthly number is published here.

## 2. Deployment shape that the infrastructure must fit

The MVP backend is a small service plus a worker. That shape is the starting point for infrastructure evaluation.

```
[Edge / TLS termination]
   |
   v
[Backend API service]   [Worker process]
   |                          |
   +-----------+--------------+
               |
   [PostgreSQL]   [encrypted object storage]   [managed secrets]   [email adapter]
```

This is deliberately simple. A more distributed shape is not proposed for the MVP. The infrastructure options below are judged on how well they fit this shape without forcing unnecessary complexity.

## 3. Candidate approaches

Three broad approaches are realistic for a small MVP backend:

1. **Managed cloud platform with container or managed compute.** For example, a major cloud provider's container service or managed compute with managed PostgreSQL, object storage, and secrets.
2. **Managed platform-as-a-service.** For example, a platform that can run the API and worker, with managed PostgreSQL and object storage available.
3. **Self-managed virtual machines.** Rejected for the MVP because it adds operational burden, security hardening, backup, and patching work before there is evidence it is worth it.

The first two are the realistic candidates. The exact brand names and regions are evaluated below as examples, not approvals.

## 4. Comparison criteria

The criteria are the ones that matter for this product and its owner decisions.

| Criterion | Why it matters |
| --- | --- |
| Regional availability and latency to Indonesia | Affects user experience and whether a candidate region such as Singapore is sensible to test. |
| Data protection and residency options | Affects `OPEN-04`, `OPEN-05`, `PRIV-01`, and provider/data-processing considerations. |
| Managed PostgreSQL quality and backup/restore support | Affects `PRIV-01`, `PRIV-02`, and the data lifecycle. |
| Object storage for files, extracted text, exports, and backups | Affects `PRIV-01` and `PRIV-02`. |
| Managed secret support | Affects `PRIV-03`. |
| Operational complexity | Affects how much ongoing work the owner and team must do. |
| Cost model | Affects `OPEN-06` and whether the MVP is affordable before it is proven. |
| Scalability path | Affects whether the first deployment can grow without a rewrite. |
| Backup and recovery | Affects `PRIV-02`. |
| Monitoring and observability | Affects `OPS-01` and `OPS-02`. |

## 5. Candidate regions

Latency and data-protection fit are legitimate reasons to weigh a region. Singapore is a candidate region for Indonesia because of its geographic and network position relative to Indonesia.

Candidate regions that are commonly associated with Singapore or nearby Southeast Asia include:

- **Singapore** as a regional candidate. Several major clouds and platforms have a Singapore or nearby Southeast Asia presence.
- Nearby regional options may also exist depending on the chosen provider.

This is an evaluation note, not a decision. The actual region must be chosen by the owner under OPEN-06 and checked for data-protection fit, latency from real Indonesia users, and cost.

Important: no claim is made here that Singapore is the best region. It is a candidate that should be tested, not an approved deployment target. Actual latency from Indonesian users must be measured; this document does not assume it.

## 6. Managed cloud platform option

A managed cloud platform can run the backend and worker, with managed PostgreSQL, object storage, and managed secrets.

Strengths:
- Strong managed services for PostgreSQL, object storage, and secrets.
- Clear backup, restore, and encryption paths when configured correctly.
- Room to scale later without changing the application shape much.

Trade-offs:
- More moving parts than a simple platform if you assemble compute, database, storage, and secrets separately.
- Cost can rise with managed-service breadth, even at small scale.
- The owner still must choose provider, region, and budget.

This option is realistic and is one of the two candidate approaches. It is not recommended over the other yet, because the owner has not chosen.

## 7. Platform-as-a-service option

A platform-as-a-service can run the API and worker with less initial setup, and can add managed PostgreSQL and object storage.

Strengths:
- Less initial operational setup for a small service.
- Easier to start with a small footprint.
- Can still meet the security requirements when configured correctly.

Trade-offs:
- Regional availability and data-protection fit depend heavily on the specific platform and region.
- Some platforms may not be available in the candidate region, or may have limited backup/restore or secret-management features.
- The owner still must choose provider, region, and budget.

This option is also realistic. It is not preferred in advance; it is one of two candidate approaches to evaluate.

## 8. Self-managed virtual machines

Self-managed VMs were considered and rejected for the MVP.

Reason:
- They add hardening, patching, backup, recovery, and operational overhead before there is evidence the MVP needs that control.
- They do not improve the MVP's core value; they increase maintenance burden.

If later phases want more control or lower unit cost at scale, self-managed infrastructure can be reconsidered then. It is not the Phase 1 recommendation.

## 9. Cost considerations

Cost is discussed as cost drivers, not as a verified monthly price, because no provider has been chosen and no plan has been priced.

Cost drivers for the MVP include:

- Backend and worker compute.
- Managed PostgreSQL, including any high-availability or backup add-ons.
- Object storage for files, extracted text, exports, and backups.
- Managed secrets.
- Transactional email provider usage, once an email provider is chosen under OPEN-07.
- Log and metric storage.
- Data transfer and egress where relevant.
- AI provider cost, which is a separate decision under OPEN-03 and is not an infrastructure hosting cost in the same sense.

What is not published here:
- A specific monthly dollar figure.
- A specific provider price quote.

Any specific number would be invented without a chosen provider and plan. Real numbers come from provider pricing after the owner chooses a direction under OPEN-06.

## 10. Operational complexity considerations

The MVP should not spend most of its energy on infrastructure operations.

Operational simplicity matters because:
- The project has no application code yet.
- The owner has not approved any paid service.
- The first deployment should be small enough to operate without a large ops effort.

Practical implications:
- Prefer managed services for PostgreSQL, object storage, and secrets rather than building those from scratch.
- Prefer one backend service plus one worker over a distributed topology.
- Prefer a small number of managed dependencies, not a long tail of auxiliary services.
- Treat observability, backup, and rollback as first-class, but do not overbuild them.

## 11. Backup and recovery

Backup and recovery are security and reliability requirements, not afterthoughts.

From `PRIV-02` and `SECURITY_ARCHITECTURE.md`:
- Backups are encrypted at rest and in transit.
- Access is restricted to operator roles.
- A restore test is completed and recorded before beta and after any storage or schema change that affects backups.
- Backup deletion and retention follow OPEN-05.

Infrastructure evaluation should therefore weigh how easily a candidate provider supports:
- automated backups
- encrypted backups
- restricted backup access
- restore testing
- backup retention control

Any infrastructure option that makes backup restore testing awkward or costly should be flagged, because `PRIV-02` requires that test.

## 12. Monitoring and observability

From `OPS-01` and `OPS-02`:
- Health checks and structured logs with correlation IDs.
- Latency, provider error rate, token usage, and cost metrics where relevant.
- Alerts for spending and error spikes.

Infrastructure evaluation should weigh how easily a candidate provider supports:
- health checks
- log aggregation or access
- basic metrics
- alerting for cost and error spikes

The MVP does not require an elaborate observability platform. It requires enough visibility to operate safely and to notice cost and error spikes.

## 13. Data protection and residency considerations

Data protection touches several open decisions:
- `OPEN-04` legal basis, age, privacy policy, and terms.
- `OPEN-05` retention, deletion, backups, and logs.
- `PRIV-01` to `PRIV-03` encryption and backup requirements.
- Provider data-processing terms under `OPEN-03` and `PRIV-04`.

Infrastructure evaluation should therefore ask:
- Where will data reside?
- What residency or processing options exist in the candidate region?
- How are encryption keys managed and separated from data?
- How are backups protected and who can access them?
- How does deletion and retention configurability map to the storage and backup model?

These questions are part of the evaluation. They do not resolve `OPEN-04`, `OPEN-05`, or `OPEN-06`. They inform them.

## 14. Singapore as a candidate region

Singapore is noted as a candidate region for latency to Indonesia and for data-protection evaluation.

What this means:
- Singapore can be evaluated against other candidate regions on latency, data protection, cost, and availability.
- It is not approved as the deployment region here.
- Any latency claim must be measured from Indonesian users; this document does not assume a result.

What this does not mean:
- That Singapore has been chosen.
- That any specific provider's Singapore region is approved.
- That data-protection or legal questions are settled.

If the owner later chooses a region, latency and data-protection fit should be confirmed, not assumed.

## 15. What no provider or region selected means for the architecture

Because OPEN-06 is unresolved, the architecture abstracts the infrastructure dependencies that would change with a provider choice:

- Object storage is abstracted.
- Managed secrets are abstracted as a category, not tied to one service.
- The deployment shape is provider-neutral.
- The architecture can be realized on more than one realistic hosting approach.

This keeps the architecture useful for later decisions without pretending a choice has been made.

## 16. Summary comparison

| Approach | Fits MVP shape | Operational effort | Backup/restore fit | Cost control | Region flexibility | Rejected or kept |
| --- | --- | --- | --- | --- | --- | --- |
| Managed cloud platform | Yes | Moderate | Strong when configured | Depends on services chosen | Usually multiple regions available | Kept as a candidate |
| Platform-as-a-service | Yes | Lower at small scale | Depends on platform | Depends on platform | Depends on platform and region | Kept as a candidate |
| Self-managed VMs | Yes technically | High for hardening, backup, recovery, patching | High effort to do well | Can be low unit cost, high ops cost | Flexible | Rejected for MVP |
| Multi-service or multi-region setup | Not needed for MVP | Higher | More complex | Higher | Higher | Rejected for MVP |

The table is comparative, not conclusive. The owner chooses the winner under OPEN-06.

## 17. Recommendation for evaluation

This document recommends an evaluation, not a selection.

Recommended evaluation steps:
1. Compare the managed cloud platform and platform-as-a-service approaches against the criteria in section 4.
2. For each realistic candidate, check Singapore or nearby Southeast Asia region availability and data-protection fit.
3. Estimate cost drivers for a small MVP deployment, then get real pricing from the provider before any spend.
4. Confirm backup, restore testing, secret management, and observability support.
5. Confirm how the chosen option handles retention configurability and deletion in line with OPEN-05.
6. Confirm data-protection and legal fit with OPEN-04 and provider data-processing terms from OPEN-03.

The outcome of that evaluation is an owner decision under OPEN-06, not a Phase 1 architecture fact.

## 18. Non-goals for infrastructure in Phase 1

- Selecting a provider, region, or budget.
- Creating cloud resources, subscriptions, domains, or spend.
- Building a multi-region, multi-service, or CDN-dependent deployment for the MVP.
- Adding Redis, queue platforms, or Kubernetes unless later evidence justifies them.
- Publishing a verified monthly price.

## 19. Open items affecting infrastructure

- OPEN-06: provider, region, budget.
- OPEN-05: retention, deletion, backups, logs.
- OPEN-04: legal basis, age, privacy policy, terms.
- OPEN-03: provider data-processing terms and any regional or ZDR needs.
- OPEN-07: email provider.

Infrastructure is one of the places where several owner decisions meet. That is why this document evaluates, compares, and defers, instead of choosing.
