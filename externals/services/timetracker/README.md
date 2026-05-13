# Time Tracker Mock API

Mock service for tracking tasks and validating daily hours (max 8h/day).

## Run the Service

```bash
uv run timetracker
```

Or directly with uvicorn:

```bash
uvicorn externals.services.timetracker.main:app --port 8002
```

## Endpoints

### Get Task Categories

Retrieves list of available task categories.

**Endpoint:** `GET /categories`

**Example Request:**

```bash
curl "http://localhost:8002/categories"
```

**Example Response:**

```json
{
  "categories": [
    {"id": 1, "name": "Development"},
    {"id": 2, "name": "Meeting"},
    {"id": 3, "name": "Research"},
    {"id": 4, "name": "Documentation"},
    {"id": 5, "name": "Code Review"},
    {"id": 6, "name": "Testing"},
    {"id": 7, "name": "Deployment"},
    {"id": 8, "name": "Training"}
  ]
}
```

### Register a Task

Creates a new task entry. Validates that total hours for the day does not exceed 8 hours.

**Endpoint:** `POST /tasks`

**Request Body:**

```json
{
  "category_id": 1,
  "activity_name": "Implement login feature",
  "hours": 2.5,
  "date": "2025-05-12"
}
```

**Example Request:**

```bash
curl -X POST "http://localhost:8002/tasks" \
  -H "Content-Type: application/json" \
  -d '{"category_id": 1, "activity_name": "Implement login feature", "hours": 2.5, "date": "2025-05-12"}'
```

**Success Response:**

```json
{
  "task": {
    "id": 1,
    "category_id": 1,
    "activity_name": "Implement login feature",
    "hours": 2.5,
    "date": "2025-05-12"
  },
  "message": "Task registered successfully. Total hours for 2025-05-12: 2.5h"
}
```

**Error Response (exceeds 8h):**

```json
{
  "detail": "Cannot register task. Adding 5h would exceed 8h limit. Current: 5h, Requested: 5h"
}
```

### Get Tasks by Date

Retrieves all tasks for a specific date.

**Endpoint:** `GET /tasks`

**Query Parameters:**
- `date` (required): Date in YYYY-MM-DD format

**Example Request:**

```bash
curl "http://localhost:8002/tasks?date=2025-05-12"
```

**Example Response:**

```json
[
  {
    "id": 1,
    "category_id": 1,
    "activity_name": "Implement login feature",
    "hours": 2.5,
    "date": "2025-05-12"
  },
  {
    "id": 2,
    "category_id": 2,
    "activity_name": "Team standup",
    "hours": 1.0,
    "date": "2025-05-12"
  }
]
```

### Health Check

**Endpoint:** `GET /health`

**Example Request:**

```bash
curl "http://localhost:8002/health"
```

**Example Response:**

```json
{
  "status": "healthy"
}
```

## Python Example

```python
import httpx

async def create_task(category_id: int, activity: str, hours: float, date: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8002/tasks",
            json={
                "category_id": category_id,
                "activity_name": activity,
                "hours": hours,
                "date": date
            }
        )
        return response.json()

async def get_categories():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8002/categories")
        return response.json()

# Usage
import asyncio
categories = asyncio.run(get_categories())
print(categories)

result = asyncio.run(create_task(1, "Implement login", 2.5, "2025-05-12"))
print(result)
```

## Validation Rules

- Maximum 8 hours per day across all tasks
- If adding a task would exceed 8h, returns HTTP 400 error
- Data is persisted in SQLite database (`timetracker.db`)