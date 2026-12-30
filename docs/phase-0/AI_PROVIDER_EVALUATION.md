# AXIOMIES — AI Provider Evaluation (OPEN-03)

**Status:** Phase 0 evidence for owner review — recommendation only, not a provider lock  
**Date:** 2026-12-30  
**Related:** [PRODUCT_DECISIONS.md](PRODUCT_DECISIONS.md) (OPEN-03, PD-03, PD-04), [PROJECT_CHARTER.md](PROJECT_CHARTER.md)

## 1. Purpose and decision status

This document compares the OpenAI API and the Anthropic Claude API as the first production provider for the MVP. It does **not** select a provider, open an account, authorize a credential, approve data-processing terms, or authorize spending. Those remain owner decisions under OPEN-03.

All product and vendor facts below were checked against official provider documentation on **2026-12-30**. Prices are list prices in USD, before tax, and change over time. Re-verify them before any spending decision.

**AXIOMIES has not tested either provider on student materials.** No AXIOMIES quality evaluation has run. Statements about model quality come from provider positioning and published benchmarks, not from our own evidence.

This document records a recommendation for owner decision. It is not an approved provider selection. Published benchmark data does not establish that one provider is superior to AXIOMIES' needs. Both OpenAI and Anthropic must undergo the same bilingual AXIOMIES evaluation before the production provider is selected.

**Evaluation access is not production approval.** Under OPEN-03, the owner may separately authorize limited evaluation-only access and a small capped evaluation budget for both OpenAI and Anthropic. That limited authorization would let the same bilingual AXIOMIES evaluation run before production provider selection. It would not select or approve a production provider, authorize production credentials or production data use, or approve production data-processing terms. No evaluation access, account, credential, or budget is authorized now. Both providers remain unapproved for production.

## 2. Consumer subscriptions are not API access

- **OpenAI:** ChatGPT and the OpenAI API platform have separate billing systems. API credits are tied to an API organization and are separate from a ChatGPT subscription. Source: OpenAI Help Center, "Managing billing for ChatGPT and the API platform", retrieved 2026-12-30.
- **Anthropic:** API access requires a Claude Console account with its own API keys and billing. The Commercial Terms say the API services are not for consumer use and that consumer offerings such as Claude.ai use the Consumer Terms. Anthropic also publishes "Why is Claude API usage billed separately from my paid Claude plan?". Sources: Anthropic Commercial Terms (effective 2025-06-17), "How can I access the Claude API?" (updated 2026-08-18), retrieved 2026-12-30.

Therefore ChatGPT Plus/Pro and Claude Pro/Max do not automatically give AXIOMIES API access. The MVP keeps AXIOMIES-managed provider access (PD-04) and does not ask users for their consumer subscriptions or API keys.

## 3. Models compared

Paired candidates at comparable list prices:

| Role | OpenAI candidate | Anthropic candidate |
| --- | --- | --- |
| Balanced default | `gpt-6.2-sol` | `claude-sonnet-5-6` |
| Economy / high volume | `gpt-6-luna` | `claude-haiku-5-5` |
| Higher quality option | `gpt-6.3-astra` | `claude-opus-5-6` |
| Intermediate option | `gpt-6.1-terra` | No direct equivalent; Claude Sonnet 5.6 is $2/$10 |

OpenAI also positions Terra between Luna and Sol; Anthropic has no model between Haiku 5.5 and Sonnet 5.6 in this comparison.

## 4. Comparison

### 4.1 Educational explanation quality

**Official evidence does not show that one provider gives better educational explanations.** Neither provider publishes an education-specific benchmark for explanation quality, and this review found no provider-run comparison of AXIOMIES-style study briefs, practice questions, or study plans.

What the official documentation says:

| Provider | Official positioning (not an AXIOMIES test) |
| --- | --- |
| OpenAI | GPT-6.3 Astra: flagship for the hardest work. GPT-6.2 Sol: "everyday work ... at scale". GPT-6.1 Terra: fast, clear natural writing. GPT-6 Luna: efficient, high-volume tasks. |
| Anthropic | Claude Opus 5.6: default starting point for most workloads. Claude Sonnet 5.6: "best combination of speed and intelligence". Claude Haiku 5.5: high-volume, latency-sensitive tasks such as classification and extraction. Claude Fable 5.2: demanding reasoning. |

At equal price, both providers claim strong general-purpose models. We cannot claim a winner for explaining exam concepts in Indonesian until we run the same bilingual task set on both providers. That is a Phase 3 evaluation gate, not a Phase 0 finding.

### 4.2 Indonesian-language performance

**Anthropic publishes Indonesian-specific scores. OpenAI's reviewed pages do not.**

Anthropic's multilingual support page reports zero-shot Global-MMLU scores as a percentage of the same model's English score. For **Indonesian**:

| Claude model | Indonesian score (% of English) |
| --- | --- |
| Claude Fable 5.2 | 99.4% |
| Claude Opus 5.6 | 99.2% |
| Claude Sonnet 5.6 | 98.6% |
| Claude Haiku 5.5 | 97.1% |

Caveats from the same page: scores use adaptive thinking at `max` effort; up to 1.7% of questions were excluded when blocked or unanswered; Anthropic says to compare languages within a model, not to rank models. **Global-MMLU is not an educational explanation benchmark.** It is a general knowledge test, not a measure of explanation clarity, study-plan quality, practice-question quality, or faithfulness to student materials. Source: Anthropic, "Multilingual support", retrieved 2026-12-30.

OpenAI's models documentation says current models support multilingual capabilities. The OpenAI pages reviewed for this evaluation did not publish an Indonesian-specific score. This is a documentation gap, not proof that OpenAI is weak in Indonesian.

**These published scores do not establish that Anthropic is superior to OpenAI.** The providers use different models and tokenizers, OpenAI has no comparable Indonesian score on the pages reviewed, and Global-MMLU does not test the AXIOMIES study workflow. Both providers must run the same bilingual AXIOMIES evaluation before production selection.

### 4.3 Input and output pricing

List prices per 1 million tokens (MTok), standard processing, USD, checked 2026-12-30. Cached input and batch rates are lower; see the provider pricing pages for full details.

| Provider / model | Input | Output | Cached input | Long-context rule | Max output |
| --- | ---: | ---: | ---: | --- | ---: |
| OpenAI `gpt-6.3-astra` | $8.00 | $40.00 | $0.40 | >272K input: $16 input / $60 output | 128K |
| OpenAI `gpt-6.2-sol` | $2.00 | $10.00 | $0.10 | >272K input: $4 input / $15 output | 128K |
| OpenAI `gpt-6.1-terra` | $1.00 | $5.00 | $0.05 | >272K input: $2 input / $7.50 output | 128K |
| OpenAI `gpt-6-luna` | $0.10 | $0.50 | $0.01 | >272K input: $0.20 input / $0.75 output | 128K |
| Anthropic `claude-opus-5-6` | $4.00 | $20.00 | $0.20 | Full 1M context at standard rates | 128K |
| Anthropic `claude-sonnet-5-6` | $2.00 | $10.00 | $0.10 | Full 1M context at standard rates | 128K |
| Anthropic `claude-haiku-5-5` | $0.10 | $0.50 | $0.01 | Prompt >100K tokens: $0.50 input / $2.50 output | 128K |

Both providers offer a 50% Batch API discount; the MVP's interactive workflow does not use Batch. Anthropic charges 1.25x input for 5-minute cache writes; OpenAI's cache writes use 30-minute or 12-hour retention at listed rates.

**Cost caveat:** equal list prices do not guarantee equal cost per document. Anthropic says its newer tokenizer produces about 30% more tokens for the same text than its older tokenizer. OpenAI uses a different tokenizer. The Phase 3 evaluation must measure real token counts and cost on Bahasa Indonesia and English study materials.

### 4.4 Context limits

| Provider | Context window | Notes |
| --- | --- | --- |
| OpenAI (candidates) | 1,050,000 tokens; maximum input 922,000; max output 128,000 | Long-context rates apply to the entire request above 272,000 input tokens. |
| Anthropic (candidates) | 1,000,000 tokens; max output 128,000 | Sonnet 5.6 and Opus 5.6 keep standard pricing across the window. Haiku 5.5 raises prices above 100,000 prompt tokens. |

Both are more than enough for the MVP's document sizes and context budgets. The MVP still enforces a per-request input budget and never silently truncates selected context (CHAT-05).

### 4.5 Streaming

- **OpenAI:** Server-sent events (SSE) with `stream: true` on the Responses API or Chat Completions. Incremental output events let the app show text as it is generated.
- **Anthropic:** Server-sent events with `"stream": true` on the Messages API. Supports text, tool-use, and thinking deltas. Anthropic notes that long requests need streaming to avoid HTTP timeouts.

Both satisfy CHAT-01 and the progress requirements in USER_WORKFLOWS. The AXIOMIES gateway should stream by default and must handle disconnects, stops, and partial output on both adapters.

### 4.6 Structured output and tools

| Capability | OpenAI | Anthropic |
| --- | --- | --- |
| JSON schema output | Structured Outputs with `json_schema` and `strict: true`; supported in Responses and Chat Completions for GPT-4o and later. | Structured outputs with `output_config.format` (`json_schema`); supported on current models. Rare schema failures can be reported through a stop reason. |
| Tool calling | Function calling; hosted tools (web search, file search, code interpreter, computer use, MCP) in the Responses API. | Client tools and server tools (for example web search); tool use across current models. |
| Fit for AXIOMIES MVP | Sufficient for study brief, practice questions, and plan schemas. Hosted tools are not needed for the MVP and should stay off. | Sufficient for the same schemas. Server tools are not needed for the MVP and should stay off. |

Both providers can return schema-shaped study content. The AI Gateway contract will depend on JSON-schema output and request cancellation, not on a provider-proprietary agent feature.

### 4.7 Data processing and retention terms

Neither provider offers zero data retention (ZDR) by default to a new standard API account. Both default to short retention for abuse or safety review.

| Aspect | OpenAI API | Anthropic Claude API |
| --- | --- | --- |
| Training on API data | API data is not used to train or improve OpenAI models unless the customer explicitly opts in (stated as of 2023-03-01). | Commercial Terms: Anthropic may not train models on Customer Content from the Services. |
| Default retention | Abuse-monitoring logs may contain prompts and responses and are kept for up to 30 days by default. Application state is stored by some endpoints; Chat Completions and Responses list "None" for application state. | Standard retention automatically deletes API inputs and outputs within 30 days of receipt or generation, except Files API or data the customer controls, agreed ZDR, Usage Policy enforcement, or legal requirements. Flagged Usage Policy violations may be kept up to 2 years; safety classification scores up to 7 years. |
| ZDR / lower retention | Zero Data Retention or Modified Abuse Monitoring available after OpenAI approval and extra requirements. | Legacy ZDR and Enterprise Frontier Safeguards ZDR are available to eligible organizations; Covered Models (Fable, Mythos, Opus 5.6) require 30-day retention unless the organization qualifies for an exception. |
| Structured-output ZDR detail | Not separately noted in the reviewed guide. | Under ZDR, prompts and outputs are not stored for structured outputs; the JSON schema is cached for up to 24 hours since last use. |
| Data residency | Available to eligible organizations on request. Regional endpoints include US, EU, Australia, India, and Japan; regional processing can add a 10% premium for eligible models. No Indonesia or Singapore region appeared in the reviewed page. | Inference geo can be `global` (default) or `us`; workspace storage geo currently supports only `us`. No Indonesia or Singapore region appeared in the reviewed page. |
| Contract docs | OpenAI Services Agreement, data controls guide, sub-processor list; DPA/terms need review before production. | Anthropic Commercial Terms, Data Processing Addendum, API and data retention page; DPA/terms need review before production. |

**Implication for AXIOMIES:** if a student selects a document as context, that content is processed by the chosen provider and may be retained by that provider for up to 30 days under standard terms. The privacy policy and in-app disclosure must say this clearly (OPEN-04, OPEN-05). If ZDR or a specific processing region becomes a requirement, it must be confirmed with the provider before launch; neither can be assumed.

### 4.8 Reliability and operational limits

| Aspect | OpenAI | Anthropic |
| --- | --- | --- |
| Status page checked 2026-12-30 | "All Systems Operational" on status.openai.com | "All Systems Operational" on status.claude.com |
| Uptime SLA | No SLA found in the developer documentation reviewed. Do not claim one without a signed agreement. | No SLA found in the provider documentation reviewed. Do not claim one without a signed agreement. |
| Rate limits | Tier-based requests and tokens per minute; limits increase with usage and spend. Example Build tier: Sol 5,000 RPM / 1,000,000 TPM; Terra and Luna have separate limits. | Organization and model-class limits for requests, input tokens, and output tokens per minute. Start tier for Sonnet 5.6 and Haiku 5.5: 4,000 RPM / 2,000,000 ITPM / 400,000 OTPM. |
| Rate and spend errors | 429 for rate limits and spend limits; 503 when a model is temporarily overloaded. Retry guidance uses `Retry-After` and backoff. | 429 for rate limits and monthly spend cap; 529 `overloaded_error` under heavy load; 5xx errors. SDKs retry 408, 409, 429, and 5xx with backoff unless headers say otherwise. Streams do not auto-retry errors. |
| Model lifecycle | Public deprecation schedule; at least 6 months notice for generally available models, at least 3 months for some variants, shorter for preview models. Pin snapshots. | Public deprecation schedule; at least 60 days notice for publicly released models. Published retirement dates: Sonnet 5.6 and Opus 5.6 not sooner than 2027-12-21; Haiku 5.5 not sooner than 2027-10-07. |
| Main operational risk | Single-provider outage or rate limit blocks AI features. Account tiers and spend limits must be sized for beta; needs retry, backoff, and honest outage states. | Same single-provider risk. Monthly spend cap returns 429 until reset, so the gateway must tell a spend-cap stop from a per-user limit. Streaming long requests matters for long generations. |

Status-page state is a point-in-time check, not a reliability score. Neither provider was load-tested by AXIOMIES.

## 5. Recommendation for OPEN-03

**Recommendation only: recommend Anthropic Claude API as the preferred candidate for owner consideration as the first production provider. No provider is approved. Both OpenAI and Anthropic must undergo the same bilingual AXIOMIES evaluation before the production provider is selected.**

Proposed model use if Anthropic is approved:

- `claude-sonnet-5-6` as the default candidate for study briefs, study plans, and chat: $2/$10, 1M context at standard pricing, published Indonesian Global-MMLU score of 98.6% of English, and retirement not sooner than 2027-12-21.
- `claude-haiku-5-5` as the economy candidate for high-volume or low-cost actions such as practice-question drafts, if the Phase 3 evaluation meets the quality bar: $0.10/$0.50 up to 100K prompt tokens and a published Indonesian score of 97.1%.

Why Anthropic is preferred:

1. It publishes Indonesian-specific Global-MMLU data for every candidate model; OpenAI does not on the pages reviewed. This is a transparency advantage only. It is not proof of better Indonesian explanations or of superiority over OpenAI.
2. Sonnet 5.6 keeps standard price across the full 1M context; OpenAI raises prices above 272K input tokens.
3. The Messages API is stateless, and Anthropic's Commercial Terms explicitly prohibit training on Customer Content. Sonnet 5.6 and Haiku 5.5 are not on Anthropic's Covered Models list that requires extra 30-day retention handling.
4. Streaming, JSON-schema outputs, tool calling, and published retirement dates cover the MVP's needs.

Why OpenAI remains a credible alternative:

1. `gpt-6.2-sol` and `gpt-6-luna` match Anthropic's list prices at the balanced and economy tiers, and `gpt-6.1-terra` adds an intermediate price point.
2. OpenAI offers hosted tools and more regional endpoints (US, EU, Australia, India, Japan), which can matter after the MVP.
3. The only clear evidence gap is the missing Indonesian-specific score; the same bilingual AXIOMIES evaluation on both providers can close it.

**Why this is not a selection:** the recommendation rests on published documentation, pricing, and terms, not on a claim that Anthropic is better at educational explanations. Global-MMLU is not an educational explanation benchmark, and published Indonesian scores do not establish superiority over OpenAI. Neither provider has been tested on AXIOMIES study tasks. Both providers must run the same bilingual AXIOMIES evaluation before production selection.

**Still pending explicit owner approval (OPEN-03):**

- Evaluation-only authorization for limited accounts, credentials, terms acceptance, and a capped evaluation budget for both providers so the same bilingual AXIOMIES evaluation can run. This is a limited authorization, not production approval; it selects neither provider for production.
- Production provider selection after the bilingual AXIOMIES evaluation, and the final production model allowlist.
- Production account ownership and organization setup.
- Production API key creation, storage, rotation, and access authorization. Keys stay only in server secrets; never in Android or the repository.
- Production monthly hard spend cap, per-user limits, and alert thresholds.
- Acceptance of provider terms, DPA, sub-processors, and data-retention settings for production; confirmation of whether ZDR or a specific region is required.
- Budget approval for any paid API usage, including any evaluation spend.

No provider account, API key, or paid service has been created or activated for this evaluation. Research used public documentation only.

## 6. Evaluation to run on both providers before production selection and spend

Before selecting a production provider or making the first production AI call, the gateway test suite must run the same fixed bilingual AXIOMIES evaluation against both OpenAI and Anthropic at paired tiers. This requires separate owner-approved evaluation-only access, terms acceptance, credentials, and a capped evaluation budget for both providers under OPEN-03. Evaluation-only authorization does not select or approve a production provider. Use synthetic or public-domain study materials, not real student data. The evaluation must be completed and reviewed by the owner before production selection. Proposed measures:

- Explanation clarity and correctness on school and university topics in Bahasa Indonesia and English, reviewed against a rubric.
- Mathematical and formula accuracy, and retention of source references.
- Indonesian fluency and natural academic tone.
- Schema adherence rate for brief, question, and plan outputs.
- Input and output token counts on the same Indonesian materials, with cost per workflow.
- Time to first token and full response time under normal conditions.
- Failure and cancellation behavior during streaming.

The results, sample inputs, and any failure cases belong in the Phase 3 report. Do not describe either provider as better for AXIOMIES or as superior in Indonesian before this evaluation is complete. The same evaluation must run on both providers before production selection.

## 7. Sources verified on 2026-12-30

| Topic | Official source URL |
| --- | --- |
| OpenAI API pricing | https://developers.openai.com/api/docs/pricing |
| OpenAI model directory | https://developers.openai.com/api/docs/models |
| OpenAI GPT-6.3 Astra | https://developers.openai.com/api/docs/models/gpt-6.3-astra |
| OpenAI GPT-6.2 Sol | https://developers.openai.com/api/docs/models/gpt-6.2-sol |
| OpenAI GPT-6.1 Terra | https://developers.openai.com/api/docs/models/gpt-6.1-terra |
| OpenAI GPT-6 Luna | https://developers.openai.com/api/docs/models/gpt-6-luna |
| OpenAI streaming (Responses) | https://developers.openai.com/api/docs/guides/streaming-responses |
| OpenAI Structured Outputs | https://developers.openai.com/api/docs/guides/structured-outputs |
| OpenAI function calling | https://developers.openai.com/api/docs/guides/function-calling |
| OpenAI data controls | https://developers.openai.com/api/docs/guides/your-data |
| OpenAI data residency | https://developers.openai.com/api/docs/guides/data-residency |
| OpenAI rate limits | https://developers.openai.com/api/docs/guides/rate-limits |
| OpenAI error codes | https://developers.openai.com/api/docs/guides/error-codes |
| OpenAI deprecations | https://developers.openai.com/api/docs/deprecations |
| OpenAI billing (ChatGPT vs API) | https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform |
| Anthropic models overview | https://platform.claude.com/docs/en/about-claude/models/overview |
| Anthropic pricing | https://platform.claude.com/docs/en/about-claude/pricing |
| Anthropic streaming | https://platform.claude.com/docs/en/build-with-claude/streaming |
| Anthropic structured outputs | https://platform.claude.com/docs/en/build-with-claude/structured-outputs |
| Anthropic tool use | https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview |
| Anthropic multilingual support and Global-MMLU | https://platform.claude.com/docs/en/build-with-claude/multilingual-support |
| Anthropic API and data retention | https://platform.claude.com/docs/en/manage-claude/api-and-data-retention |
| Anthropic data retention article | https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data |
| Anthropic data residency | https://platform.claude.com/docs/en/manage-claude/data-residency |
| Anthropic rate limits | https://platform.claude.com/docs/en/api/rate-limits |
| Anthropic errors | https://platform.claude.com/docs/en/api/errors |
| Anthropic model deprecations | https://platform.claude.com/docs/en/about-claude/model-deprecations |
| Anthropic Commercial Terms | https://www.anthropic.com/legal/commercial-terms |
| Anthropic API access support article | https://support.claude.com/en/articles/8114521-how-can-i-access-the-claude-api |
| Anthropic separate API billing article | https://support.claude.com/en/articles/9876003-why-is-claude-api-usage-billed-separately-from-my-paid-claude-plan |
| OpenAI status page | https://status.openai.com/ |
| Anthropic status page | https://status.claude.com/ |

Pricing and terms change. Check each source again before any account, purchase, or production deployment.
