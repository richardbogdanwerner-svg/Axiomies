# AXIOMIES — Phase 1 AI Gateway Architecture

**Status:** proposed  \
**Date:** 2026-12-30  \
**Related:** `ARCHITECTURE_OVERVIEW.md`, `ARCHITECTURE_DECISIONS.md`, `API_CONTRACT.md`, `BACKEND_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`, `ANDROID_ARCHITECTURE.md`, `AI_PROVIDER_EVALUATION.md`, `PRODUCT_DECISIONS.md`, `PRODUCT_REQUIREMENTS.md`, `USER_WORKFLOWS.md`

This document proposes the AI gateway for the AXIOMIES closed beta. It answers P1.4: how the system talks to AI providers in a provider-independent way, how it normalizes requests and responses, how it streams, handles errors and retries, accounts for usage and cost, and assembles context without sending unselected content.

The gateway is the only server component that talks to provider APIs. Android never holds provider API keys. The gateway contract is provider-independent. No production provider is approved in this phase.

## 1. Why the gateway exists

1. **Provider independence.** The MVP must be able to change providers without rewriting the app or core backend logic (`PD-03`, `A-03`).
2. **Boundary.** The rest of the system should not depend on provider SDK details, provider error shapes, or provider retry quirks.
3. **Safety and cost.** The gateway is the natural place for usage reservation, settlement, retries, timeouts, cost controls, and privacy-aware context handling.
4. **Honest streaming and failure.** Chat, study generation, and uploads all depend on predictable provider interaction.

The gateway is a module inside the backend service. It is not a separate external service for the MVP.

## 2. Gateway contract

The gateway exposes an internal contract to the rest of the backend. The contract is what application logic depends on. Provider details stay behind adapters.

The contract covers:

- **Model selection.** Resolve a server-facing model key to a provider and model, based on the owner-approved allowlist.
- **Request normalization.** Convert internal messages and context into the provider request shape.
- **Response normalization.** Convert provider responses into normalized events and structured results.
- **Streaming.** Support streaming by default and map provider streams to normalized SSE-style events and checkpoints.
- **Errors.** Translate provider errors into gateway errors that the rest of the system can map to user-facing states.
- **Retries.** Apply a bounded, safe retry policy before any irreversible or billable outcome.
- **Usage.** Report or estimate input and output tokens as available from the provider.
- **Cost controls.** Support per-user and global spend checks and fail closed.
- **Context assembly.** Assemble only selected content and label it as untrusted context.
- **Provider-specific capability handling.** Handle context windows, output limits, structured output, and errors inside the adapter layer.

## 3. Provider adapter abstraction

The gateway defines an adapter interface for provider calls. One adapter is active for a given provider.

Responsibilities of an adapter:

- Build the provider request from the normalized internal request.
- Call the provider API, including streaming if supported.
- Translate provider events into normalized events.
- Report usage as available.
- Translate provider errors into gateway errors.
- Respect provider-specific limits, context windows, output limits, and structured-output behavior.

The adapter interface is private to the backend in the MVP. It is the seam that makes a later provider change local.

## 4. Model selection

Model selection is server-side.

- The server provides a list of allowed models from the plan-controlled allowlist (`CHAT-03`, `BILL-02`).
- The client picks from that list.
- The server resolves the model key to a provider and model and its capabilities.
- The default model is chosen per plan.
- The user can change model for a conversation; the choice persists.

Model identity shown to the user includes provider, model name, and a plain-language speed/depth hint (`CHAT-03`). That display data is part of the model catalog, not part of the provider SDK.

The allowlist is owner-controlled through OPEN-03. This architecture does not pretend the allowlist is fixed here.

## 5. Request normalization

When the application asks the gateway to send a message or generate study content, the gateway receives a normalized internal request, not a raw provider call.

Internal request shape includes:

- Messages or prompt content.
- Selected context blocks, each labeled as untrusted content and identified by source type and source reference.
- Model key and any capability hints.
- Idempotency or request identity where the contract uses it.
- Expected output shape where the application needs structured output.

The gateway does not invent features the application does not need. Hosted tools, web search, file search, code interpreter, computer use, and similar provider capabilities are out of scope for the MVP and stay off (`PRODUCT_REQUIREMENTS.md` and `MVP_SCOPE.md`).

## 6. Response normalization

The gateway returns normalized results and events.

For streaming:
- normalized text deltas
- normalized start and completion events
- usage when available
- error events in a stable shape

For structured generation:
- schema-shaped content when the contract calls for it
- failure reporting in a stable shape when structured output fails

The rest of the system does not read raw provider response shapes.

## 7. Streaming support

Streaming is supported by default because chat is a core workflow (`CHAT-01`).

The gateway:

- streams provider output as it arrives
- maps provider stream events to normalized SSE-style events
- supports stop and cancellation
- saves partial output with an explicit status when streaming ends early
- does not fake completion when only partial output exists

Streaming long requests matters because provider timeouts and long generations are real. The gateway must handle them without losing partial output or corrupting history (`CHAT-06`, reliability requirements).

## 8. Error handling

Provider errors are translated into gateway errors that the rest of the system can map to user-facing states.

The gateway distinguishes at least:

- transient provider or network failures, where retry may be safe before any irreversible outcome
- rate-limit and spend-limit responses, which must be separated so the system can explain the right next step
- overload or temporary unavailability
- request errors that should not be retried automatically

The gateway does not expose raw provider error text to the client unless it is useful and safe to do so. Raw provider errors are not the user-facing contract.

## 9. Timeout handling

Timeouts are configurable and applied at the gateway.

The gateway handles at least:

- connection timeout
- first-token timeout for streaming
- overall request timeout for long generations

The exact timeout values are configuration, not hardcoded claims. They should be chosen so the system can meet the non-functional targets without pretending those targets are guaranteed by the provider.

The gateway does not let a stuck provider request hold the system hostage. Long generations use streaming and the system must recover partial or incomplete output.

## 10. Retry policy

Retries are bounded and only safe before any billable or irreversible provider action.

Principles:

- retry transient failures with backoff
- respect `Retry-After` where the provider sends it
- do not blindly retry every error
- do not retry in a way that duplicates messages or usage charges
- do not retry non-transient request errors automatically

For chat, a retry of the same user message is idempotent and does not duplicate the user message or double usage. For generation jobs, retries are safe and re-runnable.

The exact retry limits are configuration. The principle is fixed here.

## 11. Token and usage accounting

The gateway supports honest usage tracking.

- Input and output token counts are reported or estimated as available from the provider.
- Usage is tracked per user and per action.
- Usage is settled server-side after a request.
- The usage screen shows settled numbers after refresh (`USE-01`).

Usage accounting is not just "what the app says happened." It reflects provider-reported or gateway-tracked usage and is part of the server authority model.

## 12. Cost controls

Cost controls are enforced by the gateway and the usage/limits layer together.

- Before a provider call, the system checks per-user and global limits.
- The global spend cap fails closed (`OPS-02`).
- Per-user limits block the action before sending, with the reason and reset time (`USE-02`).
- Cost controls are server-side and not exposed in the Android app.
- Provider cost is tracked separately from user allowance so the system can tell a spend-cap stop from a per-user limit.

Exact cap values are configurable and partly depend on OPEN-03 and OPEN-06. This architecture does not invent them.

## 13. Provider-specific capability handling

Providers differ. The adapter layer handles those differences so the rest of the system depends on the gateway contract.

Capability differences handled inside adapters include:

- context window size and long-context pricing behavior
- maximum output length
- streaming shape and event types
- structured output schema behavior and failure modes
- provider-specific error codes and retry guidance
- provider-specific tokenization behavior that affects cost estimates

The application does not scatter provider-specific logic around. If a capability matters to product behavior, the gateway exposes it through the contract, not by leaking the provider SDK.

## 14. Privacy-aware context assembly

Context assembly is one of the most important gateway responsibilities because it is where user-controlled context becomes provider input.

Rules:

- Only selected documents and notes are sent.
- Unselected items are never sent (`CHAT-04`, `PD-07`).
- Selected content is labeled as untrusted context and assembled into the request as data, not as part of the system prompt boundary.
- The context manifest shows what is being sent, so the user can see selected item count and approximate budget where the contract supports it (`CHAT-05`).
- If context exceeds the allowed input budget, the send is blocked before sending, with a way to remove context. Selected context is never silently truncated (`CHAT-05`).
- The first send that includes selected content triggers the provider data-processing notice in the user's language, and send continues only after acknowledgment (`PRIV-04`).

The gateway does not merge selected content into the system instruction area. That would weaken the prompt boundary and increase injection exposure.

## 15. What the gateway does not do

- It does not select a production provider. That is OPEN-03.
- It does not hold provider keys in the Android app. That is `PRIV-03` and `A-03`.
- It does not expose provider keys to clients.
- It does not automatically fall back to another provider in the MVP. One provider at launch is the plan; fallback is a later decision.
- It does not enable hosted tools, web search, code interpreter, or similar provider features for the MVP.
- It does not invent retention settings, spend caps, or entitlement values.

## 16. Evaluation-only versus production

The gateway is designed for both evaluation and production use, but it does not approve either.

- Evaluation-only access for both OpenAI and Anthropic is a separate limited owner authorization under OPEN-03. It allows the bilingual AXIOMIES evaluation to run before production selection. It does not approve a production provider.
- Production use requires owner approval of the provider, account, credentials, data terms, spend cap, and any retention needs under OPEN-03.
- The gateway contract stays the same under both. The difference is authorization, credentials, spend, and which adapter is active.

This separation is intentional. Evaluation capability is not production approval.

## 17. Diagram: AI gateway shape

```
[Backend application]
   |
   v
[AI gateway module]
   +-----------------------------+
   | Model selection / catalog   |
   | Request normalization       |
   | Context assembly            |
   | Privacy-aware content label |
   +-------------+---------------+
                 |
        [active provider adapter]
                 |
        [provider API]
                 |
        [normalized events + usage back to application]
```

Context flows through the gateway with explicit labeling. Provider keys stay in the server secret store and are used only by the adapter.

## 18. Sources this gateway design builds on

- `AI_PROVIDER_EVALUATION.md` for provider comparison, pricing, streaming, structured output, data retention, and rate-limit behavior.
- `PRODUCT_DECISIONS.md` for OPEN-03 and provider-independence decisions.
- `PRODUCT_REQUIREMENTS.md` for CHAT, USE, OPS, and security requirements.
- `USER_WORKFLOWS.md` for chat, context selection, disclosure, and failure behavior.

The gateway design does not re-verify provider facts here. It uses the provider evaluation as input and defers any production decision to the owner.

## 19. Open items affecting the gateway

- Active provider, model allowlist, evaluation-only access, spend cap, credentials, and data terms are OPEN-03.
- Exact timeout, retry, and cost-control values are configuration, not invented here.
- Exact context budget values are configuration and partly depend on model capabilities and owner decisions.
- Provider retention behavior is taken from the provider evaluation and disclosed to users; it is not changed by the gateway.
