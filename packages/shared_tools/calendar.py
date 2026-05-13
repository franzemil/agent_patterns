import httpx
from langchain_core.tools import tool


@tool
def get_calendar_events(date: str) -> str:
    """Fetch calendar events for a specific date from the calendar service.

    Args:
        date: Date in YYYY-MM-DD format

    Returns:
        JSON string of appointments with id, title, description, start_time, end_time, date
    """
    response = httpx.get(f"http://localhost:8001/appointments?date={date}", timeout=10)
    response.raise_for_status()
    data = response.json()

    if not data.get("appointments"):
        return f"No appointments found for {date}"

    formatted = []
    for appt in data["appointments"]:
        formatted.append(
            f"- {appt['start_time']}-{appt['end_time']}: {appt['title']} - {appt['description']}"
        )

    return f"Calendar events for {date}:\n" + "\n".join(formatted)
