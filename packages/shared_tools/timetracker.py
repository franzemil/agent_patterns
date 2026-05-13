import httpx
from langchain_core.tools import tool


@tool
def get_tracker_categories() -> str:
    """Fetch available categories from the time tracker service.

    Returns:
        JSON string of categories with id and name
    """
    response = httpx.get("http://localhost:8002/categories", timeout=10)
    response.raise_for_status()
    data = response.json()

    formatted = []
    for cat in data["categories"]:
        formatted.append(f"{cat['id']} = {cat['name']}")

    return "Available categories:\n" + ", ".join(formatted)


@tool
def save_time_tracker(
    category_id: int, activity_name: str, hours: float, date: str
) -> str:
    """Save a time tracking entry to the time tracker service.

    Args:
        category_id: Category ID (1-8)
        activity_name: Description of the activity
        hours: Number of hours
        date: Date in YYYY-MM-DD format

    Returns:
        JSON response with task details and message
    """
    payload = {
        "category_id": category_id,
        "activity_name": activity_name,
        "hours": hours,
        "date": date,
    }

    response = httpx.post("http://localhost:8002/tasks", json=payload, timeout=10)
    response.raise_for_status()
    data = response.json()

    return f"Task saved successfully: {data['message']}"
