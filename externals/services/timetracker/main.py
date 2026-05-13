from fastapi import FastAPI, HTTPException
from typing import List
from .models import (
    TaskCategory,
    TaskCategoryListResponse,
    TaskCreate,
    TaskCreateResponse,
    Task,
    ErrorResponse,
)
from . import database

app = FastAPI(title="Time Tracker Mock API")

CATEGORIES = [
    TaskCategory(id=1, name="Development"),
    TaskCategory(id=2, name="Meeting"),
    TaskCategory(id=3, name="Research"),
    TaskCategory(id=4, name="Documentation"),
    TaskCategory(id=5, name="Code Review"),
    TaskCategory(id=6, name="Testing"),
    TaskCategory(id=7, name="Deployment"),
    TaskCategory(id=8, name="Training"),
]


@app.get("/categories", response_model=TaskCategoryListResponse)
def get_categories():
    return TaskCategoryListResponse(categories=CATEGORIES)


@app.post("/tasks", response_model=TaskCreateResponse)
def create_task(task: TaskCreate):
    existing_hours = database.get_total_hours_by_date(task.date)
    new_total = existing_hours + task.hours

    if new_total > 8.0:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot register task. Adding {task.hours}h would exceed 8h limit. Current: {existing_hours}h, Requested: {task.hours}h"
        )

    created_task = database.create_task(task)
    return TaskCreateResponse(
        task=created_task,
        message=f"Task registered successfully. Total hours for {task.date}: {new_total}h"
    )


@app.get("/tasks", response_model=List[Task])
def get_tasks(date: str):
    return database.get_tasks_by_date(date)


@app.get("/health")
def health_check():
    return {"status": "healthy"}