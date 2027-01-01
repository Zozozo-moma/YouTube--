# ClipHunter

AI-powered YouTube highlight cutter. Monorepo designed for GitHub Codespaces and Replit.

## Architecture

- `frontend/`: Next.js App Router, TypeScript, Tailwind.
- `backend/`: FastAPI REST API, SQLAlchemy, PostgreSQL.
- `worker/`: Celery worker, Redis queue, transcript/LLM/FFmpeg pipeline.
- MinIO locally; S3/R2 in production.

The API validates YouTube URLs and creates jobs. The worker processes jobs asynchronously, analyzes timestamped transcript segments, cuts 60–90 second clips, uploads them to private object storage, and the API returns short-lived signed URLs.

## Requirements

- Python 3.12+
- Node.js 20+
- Docker Compose (recommended for local development)
- OpenAI API key
- YouTube Data API key
- S3-compatible storage credentials for production

## Local Docker launch

1. Copy `.env.example` to `.env`.
2. Fill in `OPENAI_API_KEY` and `YOUTUBE_API_KEY`.
3. Run:

```bash
docker compose up --build
```

Open frontend at http://localhost:3000 and API docs at http://localhost:8000/docs.

## Запуск в GitHub Codespaces

1. Open the repository on GitHub and choose **Code → Codespaces → Create codespace on main**.
2. In Codespaces, open **Settings → Secrets and variables → Codespaces** and add `OPENAI_API_KEY`, `YOUTUBE_API_KEY` and production storage secrets if needed. Do not put secrets in commits.
3. For the complete local stack, ensure Docker is available in the Codespace, then run `cp .env.example .env`. Populate the local file from Codespaces secrets (or export variables in the terminal) and run `docker compose up --build`.
4. Forward ports 3000 and 8000. Set port 3000 visibility to Private unless you intentionally want to share the app.
5. For GitHub Actions, add deployment credentials under **Repository → Settings → Secrets and variables → Actions**. Workflows should read secrets from `${{ secrets.NAME }}`; never print them in logs.

## Запуск в Replit

1. In Replit, choose **Create App → Import from GitHub**, then import this repository.
2. Add secrets in **Tools → Secrets** (or the Secrets panel): `OPENAI_API_KEY`, `YOUTUBE_API_KEY`, `DATABASE_URL`, `REDIS_URL`, `S3_ENDPOINT`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_BUCKET`.
3. Replit Workspace can run the web app, API and worker as separate processes. For a reliable deployment, use separate services: frontend web deployment, API web deployment, and a persistent worker deployment. Use managed PostgreSQL, Redis and S3/R2; Docker Compose is for local/Codespaces development and is not required by Replit Deployments.
4. Set `NEXT_PUBLIC_API_URL` to the public API URL in the frontend deployment. Set `CORS_ORIGINS` in the API deployment to the frontend origin.
5. Publish the frontend and API as Replit Deployments, and run the Celery worker as a persistent background service/Reserved VM. Do not rely on an ephemeral web instance to run long video jobs.

## Environment

See `.env.example`. Never commit `.env`, API keys, database passwords or storage credentials.

## Tests

Backend:

```bash
cd backend
python -m pip install -r requirements.txt
pytest
```

Frontend:

```bash
cd frontend
npm ci
npm run lint
npm run build
```

## Legal notice

Сервис предназначен для анализа публичных видео и создания коротких фрагментов. Пользователь несёт ответственность за соблюдение авторских прав, правил YouTube и применимого законодательства. Не используйте сервис для скачивания и распространения контента без разрешения правообладателя.

The application must not bypass DRM, paywalls, age gates, private-video access controls or other access restrictions. Process only content the user is authorized to process.


## Current implementation boundary

The repository contains the UI, URL validation, job API, Redis rate limiter, YouTube Data API metadata adapter, AI selection helper, clip normalization, FFmpeg helper, storage signing helper, database models and tests. The Celery worker currently stops safely after metadata retrieval with `MEDIA_SOURCE_NOT_CONFIGURED`. This is intentional: YouTube Data API does not provide video bytes, and the media/transcript provider must be explicitly configured for content the operator is authorized to process. Do not treat this scaffold as a completed production video pipeline yet.

Before public launch, finish and test: authorized media source adapter, official/authorized captions retrieval, Whisper fallback, S3 upload and signed clip URLs, TTL cleanup, robust per-IP rate limiting behind a trusted proxy, job ownership/access controls, retries and end-to-end tests.
