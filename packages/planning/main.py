import json
from typing import TypedDict, cast

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))

from tools import (
    get_calendar_events,
    get_tracker_categories,
    git_log,
    save_time_tracker,
)


class AgentState(TypedDict):
    goal: str
    date: str
    plan: str
    calendar_data: str
    git_data: str
    categories: str
    json_output: str
    validation_errors: str
    reflection: str
    final_output: str
    reflected: bool
    saved_results: str


TOOLS = {
    "get_calendar_events": {
        "description": "Fetch calendar events for a specific date",
        "params": {"date": "YYYY-MM-DD format"},
    },
    "get_tracker_categories": {
        "description": "Fetch available time tracking categories",
        "params": {},
    },
    "git_log": {
        "description": "Get recent git commits from repository",
        "params": {"limit": "number of commits (default 10)"},
    },
}


def get_available_tools() -> str:
    tools_desc = ["Available tools:"]
    for name, info in TOOLS.items():
        params = (
            ", ".join(f"{k}: {v}" for k, v in info["params"].items()) or "no params"
        )
        tools_desc.append(f"- {name}: {info['description']} (params: {params})")
    return "\n".join(tools_desc)


def create_llm():
    return ChatOpenAI(
        model="qwen3-coder:latest",
        base_url="http://localhost:11434/v1",
        api_key=lambda: "ollama",
        temperature=0.3,
    )


def plan(state: AgentState) -> AgentState:
    llm = create_llm()

    prompt = f"""You are a planning agent. Given a user goal, create a plan to collect the necessary data.

User goal: {state["goal"]}
Date: {state["date"]}

{get_available_tools()}

Create a plan as a JSON array of steps to COLLECT data only. Do NOT include save_time_tracker in the plan.
Each step must have:
- "tool": name of the tool to call
- "params": object with parameters to pass
- "reason": why this step is needed

Example:
[
  {{"tool": "get_calendar_events", "params": {{"date": "2025-05-12"}}, "reason": "Get calendar events for the day"}},
  {{"tool": "get_tracker_categories", "params": {{}}, "reason": "Get available categories for time tracking"}},
  {{"tool": "git_log", "params": {{"limit": 10}}, "reason": "Get recent git commits"}}
]

Output ONLY valid JSON array (no markdown, no explanation)."""

    response = llm.invoke(prompt)
    plan_text = str(response.content).strip()
    plan_text = clean_json(plan_text)

    state["plan"] = plan_text.strip()
    state["calendar_data"] = ""
    state["git_data"] = ""
    state["categories"] = ""
    state["reflected"] = False
    return state


def clean_json(text: str) -> str:
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def execute_plan(state: AgentState) -> AgentState:
    try:
        plan_steps = json.loads(state["plan"])
    except json.JSONDecodeError as e:
        state["calendar_data"] = f"Invalid plan: {e}"
        return state

    for step in plan_steps:
        tool_name = step.get("tool")
        params = step.get("params", {})

        if tool_name == "get_calendar_events":
            result = get_calendar_events.invoke(params)
            state["calendar_data"] = str(result)

        elif tool_name == "get_tracker_categories":
            result = get_tracker_categories.invoke(params)
            state["categories"] = str(result)

        elif tool_name == "git_log":
            result = git_log.invoke(params)
            state["git_data"] = str(result)

    return state


def generate(state: AgentState) -> AgentState:
    llm = create_llm()

    prompt = f"""Based on the following collected data, create time tracking entries as JSON.

Calendar events:
{state["calendar_data"]}

Git commits:
{state["git_data"]}

Available categories:
{state["categories"]}

Rules:
- Total hours must EXACTLY equal 8 hours
- Use category_id from available categories
- Each entry: category_id (int), activity_name (str), hours (float), date ("{state["date"]}")

Output ONLY valid JSON array (no markdown, no explanation)."""

    response = llm.invoke(prompt)
    state["json_output"] = str(response.content).strip()
    return state


def evaluate(state: AgentState) -> AgentState:
    state["validation_errors"] = ""
    output = state.get("final_output", state.get("json_output", ""))

    try:
        data = json.loads(output)
        total_hours = sum(entry.get("hours", 0) for entry in data)

        if abs(total_hours - 8.0) < 0.01:
            state["validation_errors"] = ""
        else:
            diff = 8.0 - total_hours
            if diff > 0:
                error_msg = f"Total hours is {total_hours}, need {diff} more hours to reach 8 hours."
            else:
                error_msg = f"Total hours is {total_hours}, need {abs(diff)} less hours to reach 8 hours."
            state["validation_errors"] = error_msg

    except json.JSONDecodeError as e:
        state["validation_errors"] = f"Invalid JSON format: {str(e)}"

    return state


def should_fix(state: AgentState) -> str:
    has_error = bool(state.get("validation_errors"))
    is_reflected = state.get("reflected", False)
    if has_error:
        return "fix"
    if is_reflected:
        return "save"
    return "reflect"


def fix(state: AgentState) -> AgentState:
    llm = create_llm()

    prompt = f"""Fix the time tracking JSON to make hours sum exactly to 8.

Current JSON:
{state["json_output"]}

Error: {state["validation_errors"]}

Available categories:
{state["categories"]}

Rules:
- Total hours MUST equal exactly 8 hours

Output ONLY valid JSON array."""

    response = llm.invoke(prompt)
    state["json_output"] = str(response.content).strip()
    return state


def reflect(state: AgentState) -> AgentState:
    llm = create_llm()

    prompt = f"""Review this time tracking JSON and provide feedback.

JSON:
{state["json_output"]}

Available categories:
{state["categories"]}

Check:
1. Categories correctly assigned?
2. Hours sum to exactly 8?
3. Activities from calendar/git captured?
4. Activity names descriptive?

Output ONLY critique as text."""

    response = llm.invoke(prompt)
    state["reflection"] = response.content
    state["reflected"] = True
    return state


def improve(state: AgentState) -> AgentState:
    llm = create_llm()

    prompt = f"""Improve the time tracking JSON based on feedback.

Original:
{state["json_output"]}

Feedback:
{state["reflection"]}

Available categories:
{state["categories"]}

Rules:
- Total hours MUST equal exactly 8 hours

Output ONLY valid JSON array."""

    response = llm.invoke(prompt)
    state["final_output"] = response.content.strip()
    return state


def save_entries(state: AgentState) -> AgentState:
    output = state.get("final_output", state.get("json_output", ""))

    try:
        entries = json.loads(output)
    except json.JSONDecodeError as e:
        state["saved_results"] = f"Invalid JSON: {e}"
        return state

    results = []
    errors = []

    for entry in entries:
        try:
            result = save_time_tracker.invoke(
                {
                    "category_id": entry["category_id"],
                    "activity_name": entry["activity_name"],
                    "hours": entry["hours"],
                    "date": entry["date"],
                }
            )
            results.append(f"OK: {entry['activity_name']} ({entry['hours']}h)")
        except Exception as e:
            errors.append(
                f"FAILED: {entry['activity_name']} ({entry['hours']}h) - {str(e)}"
            )
            break

    state["saved_results"] = "\n".join(results) + (
        "\n" + "\n".join(errors) if errors else ""
    )
    return state


def workflow():
    graph = StateGraph(AgentState)

    graph.add_node("plan", plan)
    graph.add_node("execute_plan", execute_plan)
    graph.add_node("generate", generate)
    graph.add_node("evaluate", evaluate)
    graph.add_node("fix", fix)
    graph.add_node("reflect", reflect)
    graph.add_node("improve", improve)
    graph.add_node("save_entries", save_entries)

    graph.set_entry_point("plan")
    graph.add_edge("plan", "execute_plan")
    graph.add_edge("execute_plan", "generate")
    graph.add_edge("generate", "evaluate")

    graph.add_conditional_edges(
        "evaluate",
        should_fix,
        {
            "fix": "fix",
            "reflect": "reflect",
            "save": "save_entries",
        },
    )

    graph.add_edge("fix", "evaluate")
    graph.add_edge("reflect", "improve")
    graph.add_edge("improve", "evaluate")
    graph.add_edge("save_entries", END)

    return graph.compile()


def main():
    print("Running planning agent\n")

    agent = workflow()

    goal = "Create time tracking entries for today based on my calendar and recent git commits"

    result = agent.invoke(cast(AgentState, {"goal": goal, "date": "2025-05-12"}))

    print("\n" + "=" * 50)
    print("PLAN")
    print("=" * 50)
    print(result.get("plan", "N/A"))

    print("\n" + "=" * 50)
    print("CALENDAR DATA")
    print("=" * 50)
    print(result.get("calendar_data", "N/A"))

    print("\n" + "=" * 50)
    print("GIT DATA")
    print("=" * 50)
    print(result.get("git_data", "N/A"))

    print("\n" + "=" * 50)
    print("CATEGORIES")
    print("=" * 50)
    print(result.get("categories", "N/A"))

    if result.get("validation_errors"):
        print("\n" + "=" * 50)
        print("VALIDATION ERROR")
        print("=" * 50)
        print(result["validation_errors"])

    print("\n" + "=" * 50)
    print("REFLECTION")
    print("=" * 50)
    print(result.get("reflection", "N/A"))

    print("\n" + "=" * 50)
    print("FINAL OUTPUT")
    print("=" * 50)
    output = result.get("final_output", result.get("json_output", ""))
    print(output)

    if output:
        try:
            total = sum(entry.get("hours", 0) for entry in json.loads(output))
            print(f"\nTotal hours: {total}")
        except (json.JSONDecodeError, TypeError):
            pass

    if result.get("saved_results"):
        print("\n" + "=" * 50)
        print("SAVED TO TIME TRACKER")
        print("=" * 50)
        print(result["saved_results"])

    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
