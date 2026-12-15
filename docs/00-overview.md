
---

## `docs/00-overview.md`

```markdown
# Overview

A local, deterministic-first agentic workflow for procurement spend analysis, built with **LangGraph + Ollama (Qwen2.5:3B)**.

The goal was to build an agentic AI prototype for the procurement domain that works **entirely offline**, at **zero cost**, on a **4GB-VRAM laptop** — and to understand where a small language model can and cannot be trusted.

## What it does

The user asks a question in plain English (e.g. *"Which categories have maverick spend?"*). The system routes it deterministically to one of two branches:

- **Analytics branch** — Pandas tools for supplier concentration, tail spend, price variance, and contract compliance. All numbers computed in Python.
- **Policy branch** — TF-IDF retrieval (cosine similarity, bigrams) over a procurement policy document.

Results are passed to a synthesizer node, which calls Qwen2.5:3B via Ollama to draft a structured executive brief. A human approval gate then asks the user to approve or reject the brief before it is considered final.

Any node can write to an error channel that short-circuits the graph to END without crashing.

## Core design principle

**The LLM never touches numbers.** Every arithmetic, threshold, and ranking is computed in deterministic Python. The model only phrases grounded results. This boundary is the entire story of the prototype.

## Run

```powershell
python -m app.main "Which categories have maverick spend?"
python -m app.main "What is the purchase order approval limit?"
python -m app.main          # interactive mode

```

## What the prototype demonstrates

- Agentic orchestration with a typed shared state, deterministic routing, and conditional edges

- Tool grounding — every figure in a brief has a Python origin

- Empirical validation — each design decision was triggered by an observed failure, not a theory

- Governance — a human approval gate before any output is considered final

- Model-agnostic architecture — swap Qwen for Gemini, GPT, or any Ollama model without changing the graph