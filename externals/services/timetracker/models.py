from pydantic import BaseModel
from typing import List, Optional


class TaskCategory(BaseModel):
    id: int
    name: str


class TaskCategoryListResponse(BaseModel):
    categories: List[TaskCategory]


class TaskCreate(BaseModel):
    category_id: int
    activity_name: str
    hours: float
    date: str


class Task(TaskCreate):
    id: int


class TaskCreateResponse(BaseModel):
    task: Task
    message: str


class ErrorResponse(BaseModel):
    detail: str