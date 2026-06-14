#!/bin/bash
set -e

echo "Starting ELD Bot + Web Panel..."

# Run bot in background
cd /app/bot && python main.py &
BOT_PID=$!

# Run FastAPI web panel
cd /app/web_api && uvicorn main:app --host 0.0.0.0 --port 8000 &
WEB_PID=$!

echo "Bot PID: $BOT_PID | Web API PID: $WEB_PID"

# Wait for either to exit
wait -n $BOT_PID $WEB_PID
echo "One process exited. Shutting down..."
kill $BOT_PID $WEB_PID 2>/dev/null
