from pydantic import BaseModel
from typing import List


class Appointment(BaseModel):
    id: str
    title: str
    description: str
    start_time: str
    end_time: str
    date: str


class AppointmentListResponse(BaseModel):
    appointments: List[Appointment]