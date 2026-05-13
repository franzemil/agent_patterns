from fastapi import FastAPI, Query
from typing import Optional
from .models import AppointmentListResponse, Appointment
from . import mock_data

app = FastAPI(title="Google Calendar Mock API")


@app.get("/appointments", response_model=AppointmentListResponse)
def get_appointments(date: str = Query(..., description="Date in YYYY-MM-DD format")):
    appointments = mock_data.get_appointments_by_date(date)
    return AppointmentListResponse(appointments=appointments)


@app.get("/health")
def health_check():
    return {"status": "healthy"}