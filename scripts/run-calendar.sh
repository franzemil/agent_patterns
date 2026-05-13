#!/bin/bash
# Run Calendar Mock Service
.venv/bin/uvicorn externals.services.calendar.main:app --port 8001