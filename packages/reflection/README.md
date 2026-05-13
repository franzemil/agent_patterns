# Reflection Agent

## Pattern: Self-Critique with Reflection

Based on Andrew Ng's **Reflection** pattern: the agent generates an initial output, then critiques its own work to identify improvements.

## Problem Solved

Improves output quality through self-review. The LLM examines its own JSON output and provides constructive feedback, then uses that feedback to generate an improved version.

## Graph Diagram

```
┌──────────────┐     ┌─────────────┐     ┌─────────┐     ┌────────┐
│ prepare_data │────▶│ initial_call│────▶│ reflect │────▶│ improve│
└──────────────┘     └─────────────┘     └─────────┘     └────────┘
                                                                  │
                                                                  ▼
                                                               ┌─────┐
                                                               │ END │
                                                               └─────┘

prepare_data:  Reads calendar.txt and git_commits.txt
initial_call:  First LLM call - generates initial JSON
reflect:       Second LLM call - critiques the initial output
improve:       Third LLM call - produces improved JSON using reflection feedback
```

## Andrew Ng's Patterns

Implements **Reflection** pattern where the agent performs self-examination. The reflection prompt checks:
1. Are categories correctly assigned?
2. Do hours add up to 8 or less?
3. Are important activities captured?
4. Are activity names descriptive?
5. Is the date correct?

**Key insight from Andrew Ng:** Reflection is more powerful with external feedback. This agent uses self-critique (no external validation yet), so the improvement is moderate.

## Run

```bash
uv run reflection-run
```

## Improvement Over Basic

- Two-pass generation (initial → improve)
- Self-critique identifies issues
- Categories, hours, and activities are reviewed
- Still reads from static files

## State Fields

```python
class AgentState(TypedDict):
    calendar_data: str    # From files
    git_data: str        # From files
    initial_output: str  # First LLM response
    reflection: str      # Self-critique feedback
    final_output: str    # Improved JSON after reflection
```