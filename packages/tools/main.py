import json
from typing import TypedDict, cast

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from ..shared_tools import get_calendar_events, get_tracker_categories, git_log
from ..constants import MODEL_NAME, MODEL_BASE_URL, MODEL_API_KEY, MODEL_TEMPERATURE


class AgentState(TypedDict):
    date: str
    calendar_data: str
    git_data: str
    categories: str
    json_output: str
    validation_errors: str
    reflection: str
    final_output: str
    reflected: bool


def get_categories(state: AgentState) -> AgentState:
    result = get_tracker_categories.invoke({})
    state["categories"] = str(result)
    state["reflected"] = False
    return state


def get_calendar(state: AgentState) -> AgentState:
    result = get_calendar_events.invoke({"date": "2025-05-12"})
    state["calendar_data"] = str(result)
    return state


def get_git(state: AgentState) -> AgentState:
    result = git_log.invoke({"limit": 5})
    state["git_data"] = str(result)
    return state


def generate(state: AgentState) -> AgentState:
    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=lambda: MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

    prompt = f"""Based on the following information, create JSON objects for time tracking entries.

Calendar events:
{state["calendar_data"]}

Git commits:
{state["git_data"]}

Available categories:
{state["categories"]}

Rules:
- Total hours must EXACTLY equal 8 hours
- Use category_id from the available categories
- Each entry: category_id (int), activity_name (str), hours (float), date ("2025-05-12")

Output ONLY valid JSON array (no markdown, no explanation)."""

    response = llm.invoke(prompt)
    state["json_output"] = str(response.content)
    return state


def evaluate(state: AgentState) -> AgentState:
    state["reflection"] = ""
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
    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=lambda: MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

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
    state["json_output"] = str(response.content)
    return state


def reflect(state: AgentState) -> AgentState:
    llm = ChatOpenAI(
        model="qwen3-coder:latest",
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        temperature=0.3,
    )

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
    llm = ChatOpenAI(
        model="qwen3-coder:latest",
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        temperature=0.3,
    )

    prompt = f"""Improve the time tracking JSON based on feedback.

Original:
{state["json_output"]}

Feedback:
{state["reflection"]}

Available categories:
{state["categories"]}

Rules:
- Total hours MUST equal exactly 8 hours
- Use key "category_id" (integer)

Output ONLY valid JSON array."""

    response = llm.invoke(prompt)
    state["final_output"] = response.content
    return state


def save_entries(state: AgentState) -> AgentState:
    from ..shared_tools import save_time_tracker

    output = state.get("final_output", state.get("json_output", ""))
    entries = json.loads(output)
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

    graph.add_node("get_categories", get_categories)
    graph.add_node("get_calendar", get_calendar)
    graph.add_node("get_git", get_git)
    graph.add_node("generate", generate)
    graph.add_node("evaluate", evaluate)
    graph.add_node("fix", fix)
    graph.add_node("reflect", reflect)
    graph.add_node("improve", improve)
    graph.add_node("save_entries", save_entries)

    graph.set_entry_point("get_categories")
    graph.add_edge("get_categories", "get_calendar")
    graph.add_edge("get_calendar", "get_git")
    graph.add_edge("get_git", "generate")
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
    print("Running tools agent for date: 2025-05-12\n")

    agent = workflow()

    result = agent.invoke(cast(AgentState, {"date": "2025-05-12"}))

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
