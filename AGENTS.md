# Agents Demo

LangGraph agents with Ollama + HTTP tools + mock services.

## Run Agents

```bash
uv run basic-run       # Simple agent (reads txt files, LLM → JSON)
uv run reflection-run  # Adds reflection pattern
uv run feedback-run    # Adds evaluation + reflection
uv run tools-run       # Uses HTTP tools (calendar, timetracker, git)
uv run planning-run    # Dynamic planner - generates and executes plan from tools
```

## Run Services

Services must be running for `tools-run` to work:

```bash
# Terminal 1: Calendar (port 8001)
uv run uvicorn externals.services.calendar.main:app --port 8001

# Terminal 2: Time Tracker (port 8002)
uv run uvicorn externals.services.timetracker.main:app --port 8002
```

Or run via pyproject.toml scripts:
```bash
uv run calendar
uv run timetracker
```

## Architecture

- `packages/` - LangGraph agent packages (basic, reflection, feedback, tools, planning)
- `externals/services/` - Mock HTTP services (calendar, timetracker)
- `packages/tools/tools/` - Tool implementations (calendar, timetracker, git)

## Model

Uses `qwen3-coder:latest` via Ollama at `http://localhost:11434/v1`.

## Lint/Format

```bash
ruff format .   # format
ruff check .   # lint
```

Use `.venv/bin/ruff` or prefix with `uv run`.

## Key Context

- Python 3.12 with uv package manager
- Time tracker service removed 8h/day validation (allows >8h)
- Services configured in `.env` (CALENDAR_PORT=8001, TIMETRACKER_PORT=8002)
- Tools called directly in nodes (not via ToolNode/bind_tools)