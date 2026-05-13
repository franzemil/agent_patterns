from pathlib import Path
from typing import TypedDict, cast

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from ..constants import MODEL_NAME, MODEL_BASE_URL, MODEL_API_KEY, MODEL_TEMPERATURE


class AgentState(TypedDict):
    calendar_data: str
    git_data: str
    initial_output: str
    reflection: str
    final_output: str


def prepare_data(state: AgentState) -> AgentState:
    data_dir = Path(__file__).parent / "data"

    calendar_file = data_dir / "calendar.txt"
    git_file = data_dir / "git_commits.txt"

    state["calendar_data"] = calendar_file.read_text()
    state["git_data"] = git_file.read_text()

    return state


def initial_call(state: AgentState) -> AgentState:
    prompt = f"""Based on the following information, create JSON objects for time tracking entries.
Each entry should represent a distinct activity from calendar or git commits.

Calendar events for 2025-05-12:
{state["calendar_data"]}

Recent git commits:
{state["git_data"]}

Available categories (choose one per entry):
1 = Development, 2 = Meeting, 3 = Research, 4 = Documentation, 5 = Code Review, 6 = Testing, 7 = Deployment, 8 = Training

Rules:
- Total hours must NOT exceed 8 hours for the day
- Each entry should have: category_id (int), activity_name (str), hours (float), date ("2025-05-12")
- Group similar activities under one category
- Be realistic with time estimates

Output ONLY valid JSON array (no markdown, no explanation). Example format:
[{{"category_id": 1, "activity_name": "...", "hours": 2.0, "date": "2025-05-12"}}, ...]"""

    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=lambda: MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

    response = llm.invoke(prompt)
    state["initial_output"] = str(response.content)

    return state


def reflect(state: AgentState) -> AgentState:
    prompt = f"""Review the following time tracking JSON output and provide constructive feedback.
Identify any issues with categories, hours allocation, or missing activities.

Current JSON output:
{state["initial_output"]}

Check for:
1. Are categories correctly assigned based on activity names?
2. Do hours add up to 8 or less?
3. Are there missing important activities from calendar or git?
4. Is the activity_name descriptive and clear?
5. Is the date correct (2025-05-12)?

Output ONLY your critique as text, no JSON needed."""

    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=lambda: MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

    response = llm.invoke(prompt)
    state["reflection"] = str(response.content)

    return state


def improve(state: AgentState) -> AgentState:
    prompt = f"""Based on the following information, improve the time tracking JSON output.

Original output:
{state["initial_output"]}

Review feedback:
{state["reflection"]}

Calendar events for 2025-05-12:
{state["calendar_data"]}

Recent git commits:
{state["git_data"]}

Available categories (use category_id):
1 = Development, 2 = Meeting, 3 = Research, 4 = Documentation, 5 = Code Review, 6 = Testing, 7 = Deployment, 8 = Training

Rules:
- Total hours must NOT exceed 8 hours for the day
- Fix any issues identified in the review
- Keep date as "2025-05-12"
- MUST use key "category_id" (integer), NOT "category"

Output ONLY valid JSON array (no markdown, no explanation)."""

    llm = ChatOpenAI(
        model=MODEL_NAME,
        base_url=MODEL_BASE_URL,
        api_key=lambda: MODEL_API_KEY,
        temperature=MODEL_TEMPERATURE,
    )

    response = llm.invoke(prompt)
    state["final_output"] = str(response.content)

    return state


def main():
    workflow = StateGraph(AgentState)

    workflow.add_node("prepare_data", prepare_data)
    workflow.add_node("initial_call", initial_call)
    workflow.add_node("reflect", reflect)
    workflow.add_node("improve", improve)

    workflow.set_entry_point("prepare_data")
    workflow.add_edge("prepare_data", "initial_call")
    workflow.add_edge("initial_call", "reflect")
    workflow.add_edge("reflect", "improve")
    workflow.add_edge("improve", END)

    app = workflow.compile()

    result = app.invoke(cast(AgentState, {}))

    print("\n" + "=" * 50)
    print("INITIAL OUTPUT")
    print("=" * 50)
    print(result["initial_output"])
    print("\n" + "=" * 50)
    print("REFLECTION")
    print("=" * 50)
    print(result["reflection"])
    print("\n" + "=" * 50)
    print("FINAL OUTPUT")
    print("=" * 50)
    print(result["final_output"])
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
