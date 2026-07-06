# Engineering Agentic AI

Companion code for *Engineering Agentic AI* — runnable projects for every chapter, from answer-only features to bounded agent loops.

This repository grows chapter by chapter. Each project extends a single **Enterprise Action Agent** that starts local-first and gains production depth as the book progresses. Nothing resets between chapters.

## Repository layout

| Path | Chapter | What you build |
|------|---------|----------------|
| [`ch01-from-answers-to-actions/`](ch01-from-answers-to-actions/) | 1 — From Answers to Actions | Three machines: answer, workflow, bounded agent |

More chapters will appear here as the manuscript advances.

## Prerequisites

- **Python 3.11+**
- **[Ollama](https://ollama.com/)** — local model runtime (HTTP API, structured outputs)

```bash
# Install Ollama for your OS, then pull a small local model:
ollama pull qwen3.5:4b
```

The example model is a convenience, not a requirement. Set `BOOK_MODEL` to any local model that can reliably return structured JSON.

## Quick start (Chapter 1)

```bash
cd ch01-from-answers-to-actions
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Answer mode — model gives advice only
trip-agent --mode answer --request "Arrange my trip to Chicago next Tuesday."

# Workflow mode — fixed route through mock tools
trip-agent --mode workflow --request "Arrange my trip to Chicago next Tuesday."

# Agent mode — model chooses among allowed actions; runtime executes
trip-agent --mode agent --request "Arrange my trip to Chicago next Tuesday."
```

Run tests:

```bash
pytest
```

## Design principles (carried through every chapter)

1. **Story first, industry language second** — concepts are earned before terms are introduced.
2. **The model proposes; the runtime executes** — deterministic software validates, authorizes, records, and enforces limits.
3. **Choose the least autonomous design that solves the task** — answer, workflow, or agent are engineering choices, not maturity levels.
4. **Local-first** — mock and local tools isolate the idea under study; real integrations arrive in later chapters.
5. **Break it deliberately** — every chapter includes failure modes to exercise, not just happy paths.

## Book

*Engineering Agentic AI* by Kumaraguru Kandaswamy.

## License

MIT — see [LICENSE](LICENSE).
