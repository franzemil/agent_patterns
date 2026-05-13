# Agents Demo

LangGraph agents with Ollama + HTTP tools + mock services.

## Agents

| Agent | Pattern | Description |
|-------|---------|-------------|
| `basic` | Single-pass | Simple data → LLM → output |
| `reflection` | Self-critique | Initial output → reflect → improve |
| `feedback` | Validation loop | Generate → evaluate → fix if error |
| `tools` | Tool use | HTTP services + validation + reflection |
| `planning` | Dynamic planning | LLM decides which tools to call |

## Run Agents

```bash
uv run basic-run
uv run reflection-run
uv run feedback-run
uv run tools-run
uv run planning-run
```

## Services

For `tools-run` and `planning-run`, start the mock services first:

```bash
# Terminal 1
uv run calendar

# Terminal 2
uv run timetracker
```

## Architecture

```
packages/
  basic/          - Simple agent
  reflection/    - Self-critique pattern
  feedback/      - Validation loop
  tools/         - HTTP tools + reflection
  planning/      - Dynamic planner
  shared_tools/  - Common tool implementations

externals/services/
  calendar/       - Mock calendar API (port 8001)
  timetracker/    - Mock time tracker API (port 8002)
```

## Model

Uses `qwen3-coder:latest` via Ollama at `http://localhost:11434/v1`.

## Lint

```bash
ruff format .
ruff check .
```