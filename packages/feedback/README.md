# Feedback Agent

## Pattern: Evaluation + Reflection Loop

Combines **Reflection** with external validation. The agent uses code-based evaluation (checking if hours sum to exactly 8) as external feedback for reflection.

## Problem Solved

Ensures the output meets a specific requirement: total hours must equal exactly 8. This demonstrates evaluation-driven development - the agent uses programmatic validation as external feedback before reflection.

## Graph Diagram

```
┌──────────────┐     ┌──────────┐     ┌──────────┐
│ prepare_data │────▶│ generate │────▶│ evaluate │
└──────────────┘     └──────────┘     └──────────┘
                                               │
                    ┌─────────┐                │
                    │   END   │◀───────────────┤
                    └─────────┘                │
                         ▲                      │
                         │                      ▼
                    ┌────────┐           ┌──────────┐
                    │  fix   │──────────▶│ evaluate │
                    └────────┘           └──────────┘

prepare_data: Reads calendar.txt and git_commits.txt
generate:     Creates time tracking JSON (LLM)
evaluate:     Validates - checks if hours == 8 (CODE-BASED)
fix:          Fixes hours to equal 8 (LLM) - triggered if validation fails
END:          Returns valid JSON (either original or fixed)
```

## Andrew Ng's Patterns

This pattern combines **Reflection** with **Evaluation**:

1. **Code-based validation** (not LLM) checks if hours sum to exactly 8
2. If validation fails, **fix** node uses the error message as external feedback
3. This is more powerful than pure self-critique because the agent receives concrete, objective feedback

**Key insight:** External feedback makes reflection much more effective. The validation error provides specific, measurable information about what's wrong.

## Run

```bash
uv run feedback-run
```

## Improvement Over Reflection

- **Objective validation** - code checks hours == 8 exactly
- **Explicit error messages** - "need X more hours" or "need X less hours"
- **Iterative fix loop** - agent tries again with specific guidance
- Still reads from static files

## Comparison

| Aspect | Reflection | Feedback |
|--------|-----------|----------|
| Validation | Self-critique (LLM) | Code-based (objective) |
| Error specificity | General feedback | Exact hour difference |
| Loop | One improve pass | Conditional fix loop |

## State Fields

```python
class AgentState(TypedDict):
    calendar_data: str       # From files
    git_data: str           # From files
    json_output: str        # LLM-generated JSON
    validation_errors: str  # "" if valid, else specific error
    fixed_output: str       # Corrected JSON if validation failed
```