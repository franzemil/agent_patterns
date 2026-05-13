#!/bin/bash
# Run Time Tracker Mock Service
.venv/bin/uvicorn externals.services.timetracker.main:app --port 8002