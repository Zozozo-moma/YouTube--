#!/usr/bin/env bash
set -euo pipefail
# Replit Workspace expects managed PostgreSQL/Redis/S3 values in Replit Secrets.
cd "$(dirname "$0")/.."
python -m pip install -r backend/requirements.txt
npm --prefix frontend install
(cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000) &
API_PID=$!
(cd backend && celery -A app.worker:celery worker --loglevel=INFO --concurrency=1) &
WORKER_PID=$!
(cd frontend && npm run dev -- --port 3000) &
FRONTEND_PID=$!
cleanup() { kill "$API_PID" "$WORKER_PID" "$FRONTEND_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
wait
