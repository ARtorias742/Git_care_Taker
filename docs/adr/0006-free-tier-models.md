# ADR-006: Free-Tier OpenRouter Models Only

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: LLM integration - cost control

## Context

The project uses LLMs via OpenRouter for all bot operations (README generation, issue triage, dependency summaries, digests, agendas, release summaries, scanner executive summaries). Cost control is critical for a free/open-source tool.

## Decision

- **Only free-tier models** (suffix `:free` on OpenRouter) are used
- Default model: `meta-llama/llama-3.3-70b-instruct:free`
- **Automatic fallback chain** through 4 free models if primary fails
- Model selection via `OPENROUTER_MODEL` env var or `config.yaml`
- No paid model calls ever — hardcoded in `FREE_MODELS` list

## Consequences

### Positive
- Zero operational cost for LLM usage
- Automatic resilience: if one model is down/rate-limited, tries next
- Users can override with their own free model choice
- Transparent: model list visible in `llm_client.py`

### Negative
- Free models may have lower quality/availability than paid
- Rate limits on free tier may be stricter
- No access to latest/greatest models (GPT-4, Claude 3.5, etc.)

### Neutral
- Quality is sufficient for structured tasks (classification, summarization, generation from templates)

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Allow paid models with config | Better quality | Surprise costs; not free/open-source friendly | Rejected |
| Local models only (Ollama) | Full control, free | Requires GPU/heavy resources; not portable | Rejected |
| Free-tier only with fallback | Zero cost, resilient | Quality ceiling | Accepted |

## Validation

- Tests: `test_llm_client.py` covers fallback chain, JSON mode, tool calls
- Manual: `python -c "from llm_client import call_llm; print(call_llm('hi'))"` works with free model
- Fallback verified by temporarily invalidating primary model

## References

- [OpenRouter Free Models](https://openrouter.ai/models?q=free)
- `llm_client.py`: `FREE_MODELS`, `call_llm()` fallback logic