#!/usr/bin/env bash
set -euo pipefail
# Workspace convenience runner. Configure external PostgreSQL/Redis/S3 in Replit Secrets.
cd backend
python -m pip install -r requirements.txt
cd ../frontend
npm install
cd ..
(cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000) &
(cd frontend && npm run dev -- --port 3000) &
wait
