# Agentic Spend Analysis Copilot

A local, deterministic-first agentic workflow for procurement spend analysis, built with **LangGraph + Ollama (Qwen2.5:3B)**.

Full documentation is in [`docs/`](docs/).

- [Overview](docs/00-overview.md)
- [Architecture](docs/01-architecture.md)
- [Design decisions](docs/02-design-decisions.md)
- [Problems encountered and fixes](docs/03-problems-and-fixes.md)
- [Current limitations](docs/04-limitations.md)
- [Data and project layout](docs/05-data-and-layout.md)

## Quick start

```powershell
python -m app.main "Which categories have maverick spend?"
python -m app.main "What is the purchase order approval limit?"
python -m app.main          # interactive mode