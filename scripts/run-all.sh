#!/bin/bash
# Start both services in background
uv run uvicorn externals.services.calendar.main:app --port 8001 &
uv run uvicorn externals.services.timetracker.main:app --port 8002 &
sleep 3

# Run the agent
uv run python packages/tools/main.py