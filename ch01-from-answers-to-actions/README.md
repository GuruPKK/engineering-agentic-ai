# Chapter 1 — From Answers to Actions

Build three versions of the same trip assistant and compare who chooses the next step.

| Mode | Who decides | Uses external results |
|------|-------------|----------------------|
| `answer` | No next step — returns text | No |
| `workflow` | Application code (fixed route) | Yes |
| `agent` | Model proposes; runtime validates and executes | Yes |

## Setup

```bash
# 1. Install Ollama: https://ollama.com
# 2. Pull a local model
ollama pull qwen3.5:4b

# 3. Python environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Optional: point at a different local model:

```bash
export BOOK_MODEL=your-model:tag
```

## Run

```bash
trip-agent --mode answer
trip-agent --mode workflow
trip-agent --mode agent
```

With a custom request:

```bash
trip-agent --mode agent --request "Arrange my trip to Chicago next Tuesday. Keep total cost below \$1,500."
```

## Project shape

```
src/trip_agent/
├── model.py    # provider-neutral local model adapter (Ollama)
├── tools.py    # deterministic mock calendar and flight tools
├── agent.py    # state, decision schema, bounded agent loop
├── modes.py    # answer, workflow, and agent entry points
└── cli.py      # command-line interface
tests/
└── test_tools.py
```

## What to notice

**Answer mode** — useful advice, but no calendar was checked and no flight was searched. Which statements came from the model rather than an external observation?

**Workflow mode** — always checks the calendar, always searches Chicago flights. Change the request to another city; the code still searches Chicago. That is intentional: it shows where the route is fixed in code.

**Agent mode** — the model chooses among four allowed actions:

- `ask_clarification`
- `check_calendar`
- `search_flights`
- `finalize`

The runtime validates the structured proposal, executes only the matching mock tool, records the result, and asks the model what to do next. The model never calls Python directly.

## Break it deliberately

Try these failures after the happy path works:

1. **Remove the turn limit** — the agent can repeat work. Restore `max_turns` and a reasoned stop message.
2. **Add an action name the runtime does not implement** — schema validation should reject it before execution.
3. **Return malformed JSON from the model** — the call should fail visibly, not be interpreted as a tool request.
4. **Stop Ollama** — transport failure should be reported; the app must not pretend the task succeeded.
5. **Ask it to purchase a ticket** — no purchase capability exists. Capability boundaries beat prompt promises.

## Completion criteria

- [ ] All three modes run against the same local model adapter
- [ ] The workflow uses a route chosen entirely by code
- [ ] The bounded agent chooses only from the declared action enum
- [ ] The runtime executes tools; the model never calls Python directly
- [ ] The agent stops after the configured maximum number of turns
- [ ] The system never claims that a booking was made
- [ ] `pytest` passes

## Tests

```bash
pytest -v
```

Deterministic tool tests run without Ollama. Agent and workflow integration require a running local model server.
