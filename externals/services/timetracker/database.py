import sqlite3
from typing import List, Optional
from .models import Task, TaskCreate


class Database:
    def __init__(self, db_path: str = "timetracker.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                activity_name TEXT NOT NULL,
                hours REAL NOT NULL,
                date TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def get_tasks_by_date(self, date: str) -> List[Task]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT id, category_id, activity_name, hours, date FROM tasks WHERE date = ?", (date,))
        rows = cursor.fetchall()
        conn.close()
        return [Task(id=row["id"], category_id=row["category_id"], activity_name=row["activity_name"], hours=row["hours"], date=row["date"]) for row in rows]

    def get_total_hours_by_date(self, date: str) -> float:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(hours) as total FROM tasks WHERE date = ?", (date,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result[0] else 0.0

    def create_task(self, task: TaskCreate) -> Task:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (category_id, activity_name, hours, date) VALUES (?, ?, ?, ?)",
            (task.category_id, task.activity_name, task.hours, task.date)
        )
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return Task(id=task_id, **task.model_dump())


db = Database()


def get_tasks_by_date(date: str) -> List[Task]:
    return db.get_tasks_by_date(date)


def get_total_hours_by_date(date: str) -> float:
    return db.get_total_hours_by_date(date)


def create_task(task: TaskCreate) -> Task:
    return db.create_task(task)