import json
from pathlib import Path
from typing import TypedDict

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from ..constants import MODEL_NAME, MODEL_BASE_URL, MODEL_API_KEY, MODEL_TEMPERATURE


class AgentState(TypedDict):
    calendar_data: str
    git_data: str
    json_output: str
    validation_errors: str
    fixed_output: str


def prepare_data(state: AgentState) -> AgentState:
    data_dir = Path(__file__).parent / "data"

    calendar_file = data_dir / "calendar.txt"
    git_file = data_dir / "git_commits.txt"

    state["calendar_data"] = calendar_file.read_text()
    state["git_data"] = git_file.read_text()

    return state


def generate(state: AgentState) -> AgentState:
    prompt = f"""Based on the following information, create JSON objects for time tracking entries.
Each entry should represent a distinct activity from calendar or git commits.

Calendar events for 2025-05-12:
{state["calendar_data"]}

Recent git commits:
{state["git_data"]}

Available categories (choose one per entry):
1 = Development, 2 = Meeting, 3 = Research, 4 = Documentation, 5 = Code Review, 6 = Testing, 7 = Deployment, 8 = Training

Rules:
- Total hours must EXACTLY equal 8 hours for the day
- Each entry should have: category_id (int), activity_name (str), hours (float), date ("2025-05-12")
- Group similar activities under one category

Output ONLY valid JSON array (no markdown, no explanation). Example format:
[{{"category_id": 1, "activity_name": "...", "hours": 2.0, "date": "2025-05-12"}}, ...]"""

    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=lambda: MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

    response = llm.invoke(prompt)
    state["json_output"] = response.content

    return state


def evaluate(state: AgentState) -> AgentState:
    try:
        data = json.loads(state["json_output"])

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


def should_continue(state: AgentState) -> str:
    if state["validation_errors"]:
        return "fix"
    return "end"


def fix(state: AgentState) -> AgentState:
    prompt = f"""Fix the following time tracking JSON to make hours sum exactly to 8.

Current JSON output:
{state["json_output"]}

Validation error:
{state["validation_errors"]}

Calendar events for 2025-05-12:
{state["calendar_data"]}

Recent git commits:
{state["git_data"]}

Available categories:
1 = Development, 2 = Meeting, 3 = Research, 4 = Documentation, 5 = Code Review, 6 = Testing, 7 = Deployment, 8 = Training

Rules:
- Total hours MUST equal exactly 8 hours
- Fix the hours to meet the 8-hour requirement
- Keep the same categories and activity names if possible

Output ONLY valid JSON array (no markdown, no explanation)."""

    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

    response = llm.invoke(prompt)
    state["fixed_output"] = response.content

    return state


def main():
    workflow = StateGraph(AgentState)

    workflow.add_node("prepare_data", prepare_data)
    workflow.add_node("generate", generate)
    workflow.add_node("evaluate", evaluate)
    workflow.add_node("fix", fix)

    workflow.set_entry_point("prepare_data")
    workflow.add_edge("prepare_data", "generate")
    workflow.add_edge("generate", "evaluate")

    workflow.add_conditional_edges(
        "evaluate",
        should_continue,
        {
            "fix": "fix",
            "end": END,
        },
    )

    workflow.add_edge("fix", END)

    app = workflow.compile()

    result = app.invoke({})

    print("\n" + "=" * 50)
    print("INITIAL OUTPUT")
    print("=" * 50)
    print(result["json_output"])

    if result["validation_errors"]:
        print("\n" + "=" * 50)
        print("VALIDATION ERRORS")
        print("=" * 50)
        print(result["validation_errors"])
        print("\n" + "=" * 50)
        print("FIXED OUTPUT")
        print("=" * 50)
        print(result["fixed_output"])

        final_output = result["fixed_output"]
    else:
        final_output = result["json_output"]

    print("\n" + "=" * 50)
    print("FINAL JSON OUTPUT")
    print("=" * 50)
    print(final_output)

    total = sum(entry.get("hours", 0) for entry in json.loads(final_output))
    print(f"\nTotal hours: {total}")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
