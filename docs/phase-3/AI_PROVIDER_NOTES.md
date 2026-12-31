# AXIOMIES — Phase 3 AI Provider Notes (Evaluation Candidates)

**Status:** verification notes for evaluation only  \
**Date:** 2026-12-31  \
**Related:** [AI_GATEWAY_IMPLEMENTATION.md](AI_GATEWAY_IMPLEMENTATION.md), [AI_PROVIDER_EVALUATION.md](../phase-0/AI_PROVIDER_EVALUATION.md), [OWNER_DECISIONS_2026-12-31.md](../decisions/OWNER_DECISIONS_2026-12-31.md)

The owner added **DeepSeek 4.1** as a third evaluation candidate on 2026-12-31. No provider is approved. No account, key, evaluation access, or spend was created.

## 1. DeepSeek API facts verified on 2026-12-31

Source: official DeepSeek API docs, Models & Pricing: <https://api-docs.deepseek.com/quick_start/pricing>

| Item | Official value |
| --- | --- |
| API base URL | `https://api.deepseek.com` (OpenAI format); `https://api.deepseek.com/anthropic` (Anthropic format) |
| Model for 4.1 Flash | `deepseek-flash`, served by DeepSeek-V4.1-Flash-1214 |
| Other model | `deepseek-v4-pro` (DeepSeek-V4-Pro-0813) |
| Context / max output | 1M tokens / up to 384K tokens |
| Price, `deepseek-flash`, input cache miss | $0.30 / 1M peak; $0.15 / 1M off-peak |
| Price, `deepseek-flash`, input cache hit | $0.006 / 1M peak; $0.003 / 1M off-peak |
| Price, `deepseek-flash`, output | $1.20 / 1M peak; $0.60 / 1M off-peak |
| Price, `deepseek-v4-pro`, input cache miss | $1.32 / 1M peak; $0.66 / 1M off-peak |
| Price, `deepseek-v4-pro`, output | $3.96 / 1M peak; $1.98 / 1M off-peak |
| Peak hours | 01:00–04:00 and 06:00–10:00 UTC, Monday to Friday, excluding Chinese public holidays; off-peak is half price |
| Features listed | JSON output, tool calls, Responses API, Anthropic API format, chat prefix completion, vision on `deepseek-flash` only |

Prices are list prices in USD before tax and change over time. Re-verify before any spend.

## 2. DeepSeek data terms (for legal review before any use)

Official sources checked on 2026-12-31:

- Open Platform Terms of Service: <https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html>
- Privacy Policy: <https://cdn.deepseek.com/policies/en-US/deepseek-privacy-policy.html>
- Terms of Use: <https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html>

Key points a legal and privacy review must weigh:

- The controller is Hangzhou DeepSeek Artificial Intelligence Co., Ltd., registered in China.
- The privacy policy says personal data is directly collected, processed, and stored in the People's Republic of China. This is a cross-border transfer for Indonesian students' data and needs review against Indonesia's PDP Law and AXIOMIES's own disclosure duties.
- The privacy policy lists use of inputs to improve and train technology, with a right to opt out; the Open Platform terms make the developer responsible for end-user personal data and for responding to data-subject requests.
- Retention is described as "for as long as you have an account" plus legal and safety needs; a fixed retention period is not stated for API inputs.
- The Open Platform terms assign output rights to the developer and require keeping API keys secret and out of client code.

This is not a legal conclusion. No DeepSeek data-processing terms are accepted. OPEN-03 and OPEN-04 stay open.

## 3. Candidate set

| Candidate | Evaluation status | Production status |
| --- | --- | --- |
| Anthropic Claude API | Phase 0 candidate; not accessed | Not approved |
| OpenAI API | Phase 0 candidate; not accessed | Not approved |
| DeepSeek 4.1 (`deepseek-flash`) | Added by owner on 2026-12-31; not accessed | Not approved |

All three need the same bilingual AXIOMIES evaluation before a production choice. Evaluation budget and evaluation-only access are not set.

## 4. Provider-independent gateway in code

`backend/app/gateway.py` defines the adapter interface and normalized request shape. Only `FakeAdapter` exists for local tests. No real provider adapter is wired, and the default config allows no model and sets the global spend cap to 0 (fail closed). Adding a real adapter is a later, owner-approved step under OPEN-03.
