# Planning Agent

## Pattern: Planning + Tool Use + Evaluation + Reflection

Based on Andrew Ng's **Planning** pattern - the agent dynamically decides which tools to call based on the user's goal. This is the most advanced single-agent pattern in this demo.

## Problem Solved

The agent doesn't have a fixed workflow hardcoded. Instead, it analyzes the user's goal and **generates a plan** specifying which tools to call and in what order. This makes the agent more flexible and adaptable.

## Graph Diagram

### Simplified Flow

```
                    ┌─────────────┐
                    │    plan     │
                    │(LLM decides)│
                    └──────┬──────┘
                           │
                           ▼
                   ┌───────────────┐
                   │ execute_plan  │
                   │(dynamic calls)│
                   └──────┬────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
    get_calendar    get_categories    get_git
          │               │               │
          └───────────────┼───────────────┘
                          │
                          ▼
                   ┌──────────┐
                   │ generate  │
                   └──────┬────┘
                          │
                          ▼
                   ┌──────────┐
                   │ evaluate  │──────┐
                   └─────┬────┘      │
                         │     ┌─────┴─────┐
                         │     ▼          ▼
                    ┌────┴────┐  fix   reflect   save
                    ▼         └─────────────────▶END
              fix/reflect
                   │
                   ▼
                 improve ──▶ evaluate
```

### Full Mermaid Diagram

```mermaid
flowchart TD
    Start([Start]) --> Plan[plan]
    Plan --> Execute[execute_plan]

    subgraph DataCollection[Data Collection - Dynamic]
        Execute --> Calendar[get_calendar]
        Execute --> Categories[get_categories]
        Execute --> Git[get_git]
    end

    Calendar --> Generate[generate]
    Categories --> Generate
    Git --> Generate

    Generate --> Evaluate[evaluate]

    Evaluate -->|Validation Fail| Fix[fix]
    Evaluate -->|Validation Pass| Reflect{reflected?}
    Fix --> Evaluate

    Reflect -->|No| Reflection[reflect]
    Reflection --> Improve[improve]
    Improve --> Evaluate
    Reflect -->|Yes| Save[save_entries]
    Save --> End([END])

    style Plan fill:#e3f2fd
    style Execute fill:#e3f2fd
    style DataCollection fill:#f3e5f5
    style Generate fill:#fff3e0
    style Evaluate fill:#e1f5fe
```

### Node Descriptions

| Node | Description |
|------|-------------|
| `plan` | LLM analyzes goal and generates JSON plan with tool calls |
| `execute_plan` | Dynamically executes the plan - calls tools based on LLM's decision |
| `get_calendar` | HTTP GET `/appointments?date=` from Calendar service |
| `get_categories` | HTTP GET `/categories` from Time Tracker service |
| `get_git` | Execute `git_log` to get recent commits |
| `generate` | LLM creates final JSON from collected data |
| `evaluate` | Code-based validation: check if hours == 8 |
| `fix` | Fix hours if validation fails (LLM) |
| `reflect` | Self-critique the JSON output (LLM) |
| `improve` | Apply feedback to create better JSON (LLM) |
| `save_entries` | HTTP POST `/tasks` to save time entries |

### What Makes This Different

| Aspect | Tools Agent | Planning Agent |
|--------|-------------|----------------|
| Tool selection | Hardcoded order | Dynamic (LLM decides) |
| Plan aware | No | Yes - sees the plan |
| Flexibility | Fixed workflow | Adapts to goal |

## Andrew Ng's Patterns

Implements **Planning** pattern:
1. **plan** node - LLM analyzes goal and creates a step-by-step plan
2. **execute_plan** - dynamically runs tools based on the generated plan
3. The agent decides *what* to call, not just *when* to call it

The plan specifies:
- Which tools to use
- Parameters for each tool
- Reasoning for each step

## Run

```bash
# Terminal 1: Start calendar service
uv run calendar

# Terminal 2: Start time tracker service
uv run timetracker

# Terminal 3: Run agent
uv run planning-run
```

## Example Plan Generated

```json
[
  {"tool": "get_calendar_events", "params": {"date": "2025-05-12"}, "reason": "Get calendar events for the day"},
  {"tool": "get_tracker_categories", "params": {}, "reason": "Get available categories"},
  {"tool": "git_log", "params": {"limit": 10}, "reason": "Get recent git commits"}
]
```

The LLM decides what data is needed based on the goal.

## State Fields

```python
class AgentState(TypedDict):
    goal: str              # User's goal
    date: str             # Target date
    plan: str             # LLM-generated plan (JSON array)
    calendar_data: str    # From execute_plan
    git_data: str         # From execute_plan
    categories: str       # From execute_plan
    json_output: str      # From generate
    validation_errors: str
    reflection: str       # From reflect
    final_output: str     # After improve
    reflected: bool
    saved_results: str    # From save_entries
```

## Key Insight

This demonstrates the full power of agentic AI:
- **Planning** - LLM decomposes the task
- **Tool Use** - calls external services
- **Evaluation** - validates output
- **Reflection** - self-critique with external data

All driven by a dynamic plan rather than hardcoded workflow.