
---

## `docs/01-architecture.md`

```markdown
# Architecture

A five-node state machine managed by LangGraph. Every node reads from and writes to a shared typed state dictionary (`AgentState` in `app/state.py`).

## The five nodes

1. **Planner** — reads the question, uses keyword and intent-pattern rules to decide whether it is an analytics question or a policy question. Deterministic, no LLM.
2. **Analytics** — loads the spend CSV, calls five Pandas tools, stores results (including precomputed rankings and a bounded savings estimate) in state.
3. **Policy** — retrieves the top two matching policy sections via TF-IDF over a five-section policy document.
4. **Synthesizer** — takes the grounded outputs and asks Qwen2.5:3B to draft a brief as a validated Pydantic object. The prompt contains strict rules: use only numbers from DATA, never compute, never use superlatives unless they match a precomputed rank, never cross-join fields from different tools.
5. **Approval** — marks the brief as needing human sign-off. The CLI collects the y/n decision.

## Routing logic

Conditional edges after the planner, after both executors, and after the synthesizer all check the error channel first and route to END if any upstream node failed.

- planner → analytics → synthesizer → approval → END
- planner → policy → synthesizer → approval → END
- any node with error → END (short-circuit)


## State schema

`AgentState` is a `TypedDict` with `total=False`. It holds:

- `question` — the input
- `route` — planner output: `"analytics"` or `"policy"`
- `analytics_result` — the analytics tool outputs (singular key)
- `policy_context` — the retrieved policy chunks
- `final_answer` — human-readable brief text
- `brief` — the structured `Brief` object as a dict
- `needs_approval`, `approved` — governance flags
- `error` — the error channel

`Brief` is a Pydantic model with four required fields: `headline`, `key_findings`, `recommendations`, `policy_citations`. All fields are `str` or `list[str]` — the LLM never stores a numeric type.

## Error handling

Every conditional edge checks `state.get("error")` and routes to `END` on failure. The synthesizer also short-circuits internally. This is defense in depth — the graph never calls an LLM on broken input.

## Human approval

`approval_node` sets `needs_approval=True` and `approved=False`. The CLI in `app/main.py` collects the y/n decision after the graph returns. In production, LangGraph's `interrupt()` with a checkpointer would provide durable mid-graph pauses — the governance boundary is the same.