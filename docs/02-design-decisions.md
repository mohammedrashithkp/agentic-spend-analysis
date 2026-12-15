# Design decisions

Each decision was made in response to an observed failure — not from theory. The "evidence" column is what we saw in testing.

| Decision | Evidence that drove it |
|---|---|
| **Deterministic planner** (keyword + intent patterns) | qwen2.5:3b tool calling works for a single tool with correct argument types, but multi-way routing under a long prompt is unreliable at 3B scale. Rule-based routing is explainable, free, and never hallucinates a route. |
| **All arithmetic in Pandas** | The model turned "1.2 lakh rupees" into `1.2` — a unit-comprehension failure that Pydantic accepted silently. Every number in the brief is computed in Python and passed to the model as JSON. |
| **Precomputed rankings in tool outputs** | The model produced three false superlatives ("highest" for Consulting, Travel, and Marketing) in one brief. Added `ranked_by_off_contract_pct` and `ranked_by_off_contract_spend` to the tool output. Prompt rules allow a superlative only if it matches rank 1. |
| **TF-IDF policy retrieval** (scikit-learn, bigrams) | Five policy sections — lexical matching is sufficient. `ngram_range=(1,2)` captures multi-word terms like "purchase order" and "tail spend". Deterministic, fast, and swappable for embeddings behind the same `_retrieve()` interface. |
| **`with_structured_output(Brief)`** | Validates LLM JSON against a Pydantic schema before it enters state. On failure, writes to error channel instead of passing malformed data downstream. |
| **Human approval gate** | The agent never takes an irreversible action without a human. `approval_node` sets `needs_approval`; CLI collects the y/n decision. |
| **Local Ollama, not cloud API** | Zero cost, zero rate limits, full privacy, works offline. The LLM client is a single `ChatOllama` instance — swapping to Gemini is a one-line change. Architecture is model-agnostic by design. |
| **All `Brief` fields required** (no defaults) | `Field(default_factory=list)` produced a Pydantic JSON schema warning under `with_structured_output`, and a `default=list` bug set the default to the `list` class itself. Required fields force loud validation failures instead of silent empty lists. |
| **Error channel** (state field, not exceptions) | A raised exception aborts the whole graph. A node that returns `{"error": ...}` lets the graph route to END and still emit a stub answer. |