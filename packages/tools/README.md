# Tools Agent

## Pattern: Tool Use + Evaluation + Reflection

Based on Andrew Ng's **Tool Use** pattern - the agent calls external HTTP services (Calendar, Time Tracker, Git) to gather dynamic data. Combined with evaluation and reflection for quality assurance.

## Problem Solved

Moves from static file reading to **dynamic data collection** via HTTP APIs. The agent fetches real calendar events, git commits, and time tracking categories from running services.

## Graph Diagram

### Simplified Flow

```
Data Collection          Generation           Validation Loop
┌─────────────┐         ┌──────────┐         ┌──────────┐
│ get_calendar │────────▶│ generate │────────▶│ evaluate │
│ get_git      │         │          │         │          │
│ get_categories│         │          │         │    │     │
└─────────────┘         └──────────┘         └────┬─────┘
                                                  │
                      ┌──────────┐         ┌──────┴──────┐
                      │   END    │◀────────│ fix/reflect │
                      └──────────┘         │   /save     │
                                           └─────────────┘
```

### Full Mermaid Diagram

```mermaid
flowchart TD
    Start([Start]) --> Categories[get_categories]
    Categories --> Calendar[get_calendar]
    Calendar --> Git[get_git]
    Git --> Generate[generate]
    Generate --> Evaluate[evaluate]

    Evaluate -->|Validation Pass| Reflect{reflected?}
    Evaluate -->|Validation Fail| Fix[fix]
    Fix --> Evaluate

    Reflect -->|No| Reflection[reflect]
    Reflection --> Improve[improve]
    Improve --> Evaluate
    Reflect -->|Yes| Save[save_entries]
    Save --> End([END])

    style Evaluate fill:#e1f5fe
    style Fix fill:#ffebee
    style Reflect fill:#fff3e0
    style Save fill:#e8f5e9
```

### Node Descriptions

| Node | Description |
|------|-------------|
| `get_categories` | HTTP GET `/categories` from Time Tracker service |
| `get_calendar` | HTTP GET `/appointments?date=` from Calendar service |
| `get_git` | Execute `git_log` to get recent commits |
| `generate` | LLM creates JSON from collected data |
| `evaluate` | Code-based validation: check if hours == 8 |
| `fix` | Fix hours if validation fails (LLM) |
| `reflect` | Self-critique the JSON output (LLM) |
| `improve` | Apply feedback to create better JSON (LLM) |
| `save_entries` | HTTP POST `/tasks` to save time entries |

## Andrew Ng's Patterns

Implements **Tool Use** pattern:
- Connects to external HTTP services (Calendar, Time Tracker)
- Uses tools to gather dynamic data, not static files
- Makes decisions about which tools to call (static order, not dynamic)

Also includes:
- **Evaluation** - code-based validation of hours == 8
- **Reflection** - self-critique after validation passes

## Run

```bash
# Terminal 1: Start calendar service
uv run calendar

# Terminal 2: Start time tracker service
uv run timetracker

# Terminal 3: Run agent
uv run tools-run
```

## Services Required

- **Calendar** (port 8001): `GET /appointments?date=YYYY-MM-DD`
- **Time Tracker** (port 8002): `GET /categories`, `POST /tasks`

## Improvement Over Feedback

- **Dynamic data** - HTTP APIs instead of static files
- **External tools** - real calendar and git data
- **Persistence** - can save entries to time tracker
- Full evaluation + reflection loop with external data

## State Fields

```python
class AgentState(TypedDict):
    date: str              # Target date for tracking
    calendar_data: str     # From HTTP /appointments
    git_data: str          # From git log
    categories: str        # From HTTP /categories
    json_output: str       # LLM-generated JSON
    validation_errors: str # "" if valid
    reflection: str        # Self-critique
    final_output: str      # After improve
    reflected: bool       # Has reflection occurred
```