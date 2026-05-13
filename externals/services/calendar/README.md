# Google Calendar Mock API

Mock service that simulates Google Calendar API functionality.

## Run the Service

```bash
uv run calendar
```

Or directly with uvicorn:

```bash
uvicorn externals.services.calendar.main:app --port 8001
```

## Endpoints

### Get Appointments

Retrieves all appointments for a specific date.

**Endpoint:** `GET /appointments`

**Query Parameters:**
- `date` (required): Date in YYYY-MM-DD format

**Example Request:**

```bash
curl "http://localhost:8001/appointments?date=2025-05-12"
```

**Example Response:**

```json
{
  "appointments": [
    {
      "id": "1",
      "title": "Team Standup",
      "description": "Daily team sync meeting",
      "start_time": "09:00",
      "end_time": "09:30",
      "date": "2025-05-12"
    },
    {
      "id": "2",
      "title": "Client Call",
      "description": "Discuss project requirements with client",
      "start_time": "10:00",
      "end_time": "11:00",
      "date": "2025-05-12"
    },
    {
      "id": "3",
      "title": "Lunch Break",
      "description": "",
      "start_time": "12:00",
      "end_time": "13:00",
      "date": "2025-05-12"
    }
  ]
}
```

### Health Check

**Endpoint:** `GET /health`

**Example Request:**

```bash
curl "http://localhost:8001/health"
```

**Example Response:**

```json
{
  "status": "healthy"
}
```

## Available Mock Data

| Date | Appointments |
|------|--------------|
| 2025-05-12 | Team Standup, Client Call, Lunch Break |
| 2025-05-13 | Sprint Planning |

## Python Example

```python
import httpx

async def get_appointments(date: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://localhost:8001/appointments?date={date}")
        return response.json()

# Usage
import asyncio
result = asyncio.run(get_appointments("2025-05-12"))
print(result)
```