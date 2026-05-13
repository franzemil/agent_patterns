# Basic Agent

## Pattern: Single-Pass Generation

This is the baseline agent that demonstrates the simplest LangGraph workflow: read data from files, pass it to an LLM, and get output.

## Problem Solved

Provides a minimal working example of a LangGraph agent. It reads calendar events and git commits from text files, sends them to the LLM, and receives time tracking entries in JSON format.

## Graph Diagram

```
┌──────────────┐     ┌──────────┐     ┌─────┐
│ prepare_data │────▶│ call_llm  │────▶│ END │
└──────────────┘     └──────────┘     └─────┘

prepare_data: Reads calendar.txt and git_commits.txt
call_llm:     Sends data to LLM, receives JSON output
END:          Returns final JSON result
```

## Andrew Ng's Patterns

This agent demonstrates **zero-shot prompting** - a single LLM call without any agentic patterns. It's the baseline to compare against agentic workflows.

## Run

```bash
uv run basic-run
```

## Key Limitations

- No validation (hours may not sum to 8)
- No self-correction mechanism
- Static data sources (reads from local files)
- Single pass with no reflection

## State Fields

```python
class AgentState(TypedDict):
    calendar_data: str   # Content from calendar.txt
    git_data: str       # Content from git_commits.txt
    json_output: str    # LLM-generated JSON
```