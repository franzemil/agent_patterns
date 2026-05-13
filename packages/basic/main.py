from pathlib import Path
from typing import TypedDict, cast

from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from ..constants import MODEL_NAME, MODEL_BASE_URL, MODEL_API_KEY, MODEL_TEMPERATURE


class AgentState(TypedDict):
    calendar_data: str
    git_data: str
    json_output: str


def prepare_data(state: AgentState) -> AgentState:
    data_dir = Path(__file__).parent / "data"

    calendar_file = data_dir / "calendar.txt"
    git_file = data_dir / "git_commits.txt"

    state["calendar_data"] = calendar_file.read_text()
    state["git_data"] = git_file.read_text()

    return state


def call_llm(state: AgentState) -> AgentState:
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
    state["json_output"] = str(response.content)

    return state


def main():
    workflow = StateGraph(AgentState)

    workflow.add_node("prepare_data", prepare_data)
    workflow.add_node("call_llm", call_llm)

    workflow.set_entry_point("prepare_data")
    workflow.add_edge("prepare_data", "call_llm")
    workflow.add_edge("call_llm", END)

    app = workflow.compile()

    result = app.invoke(cast(AgentState, {}))

    print(result["json_output"])


if __name__ == "__main__":
    main()
