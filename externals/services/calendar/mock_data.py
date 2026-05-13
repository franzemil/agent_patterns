from typing import Dict, List
from .models import Appointment

appointments_db: Dict[str, List[Appointment]] = {
    "2025-05-12": [
        Appointment(
            id="1",
            title="Team Standup",
            description="Daily team sync meeting",
            start_time="09:00",
            end_time="09:30",
            date="2025-05-12"
        ),
        Appointment(
            id="2",
            title="Client Call",
            description="Discuss project requirements with client",
            start_time="10:00",
            end_time="11:00",
            date="2025-05-12"
        ),
        Appointment(
            id="3",
            title="Lunch Break",
            description="",
            start_time="12:00",
            end_time="13:00",
            date="2025-05-12"
        ),
    ],
    "2025-05-13": [
        Appointment(
            id="4",
            title="Sprint Planning",
            description="Plan next sprint tasks",
            start_time="14:00",
            end_time="15:30",
            date="2025-05-13"
        ),
    ],
}


def get_appointments_by_date(date: str) -> List[Appointment]:
    return appointments_db.get(date, [])