# AXIOMIES — Phase 3 AI Gateway Implementation

**Status:** implemented for local tests with a fake adapter; no real provider is active  \
**Date:** 2026-12-31  \
**Related:** [AI_GATEWAY_ARCHITECTURE.md](../phase-1/AI_GATEWAY_ARCHITECTURE.md), [API_CONTRACT.md](../phase-1/API_CONTRACT.md), [AI_PROVIDER_NOTES.md](AI_PROVIDER_NOTES.md)

## 1. What is implemented

- `backend/app/gateway.py`: provider adapter interface, normalized `GatewayRequest`, `GatewayResult`, bounded error type, and `FakeAdapter` for tests. The system prompt stays separate from selected context. Selected context is a separate data list marked `trusted: false`.
- Model catalog is server-side from `AXIOMIES_ALLOWED_MODELS`. The default is empty, so `GET /v1/models` returns nothing and AI actions return `provider_not_configured`.
- Chat streaming (`POST /v1/conversations/{id}/messages`) uses SSE events: `start`, `delta`, `usage`, `complete`, and `error`. Partial output is saved with status `incomplete` or `error`. A provider failure mid-stream keeps the partial text.
- Usage reservations happen before the provider call and settle after. Failed provider calls settle the partial output usage.
- The global spend cap fails closed with HTTP 503 `service_unavailable`; it is not reported as a user limit.
- Retry with the same `request_id` replays the stored answer and creates no new message or usage.
- Provider data-processing notice is required before the first send with selected context, stored via `PATCH /v1/account/preferences`.
- Context over budget returns HTTP 413 `context_over_budget` before any message or usage is saved. Selected context is never truncated silently.

## 2. What is not implemented or not verified

- No real provider adapter (Anthropic, OpenAI, or DeepSeek). This is deliberate until OPEN-03 access, budget, terms, and keys are approved.
- No evaluation has run. Quality, token cost, latency, and streaming behavior against real providers are unverified.
- No live provider credential or network call was made.
