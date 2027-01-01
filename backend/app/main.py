from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.config import settings
from app.db import Base, engine, get_db
from app.models import Job
from app.youtube import extract_video_id, VideoUrlError
from app.worker import process_job

Base.metadata.create_all(bind=engine)
app = FastAPI(title="ClipHunter API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.CORS_ORIGINS.split(",") if x.strip()], allow_credentials=False, allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type"])

class CreateJob(BaseModel):
    url: str = Field(min_length=12, max_length=2048)
    rights_confirmed: bool = True

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/jobs", status_code=202)
def create_job(body: CreateJob, request: Request, db: Session = Depends(get_db)):
    if not body.rights_confirmed:
        raise HTTPException(400, detail={"code": "RIGHTS_CONFIRMATION_REQUIRED", "message": "Подтвердите право на обработку видео."})
    try:
        video_id = extract_video_id(body.url)
    except VideoUrlError as exc:
        raise HTTPException(400, detail={"code": "INVALID_YOUTUBE_URL", "message": str(exc)})
    # Basic per-IP limit. In production use Redis atomic counters and trusted proxy config.
    ip = request.client.host if request.client else "unknown"
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    count = db.scalar(select(func.count()).select_from(Job).where(Job.source_url.like(f"%{video_id}%"), Job.created_at >= since))
    if count and count >= settings.RATE_LIMIT_JOBS_PER_HOUR:
        raise HTTPException(429, detail={"code": "RATE_LIMITED", "message": "Лимит задач на час исчерпан."})
    job = Job(source_url=body.url, video_id=video_id, status="queued", progress=0, expires_at=datetime.now(timezone.utc) + timedelta(hours=settings.FILE_TTL_HOURS))
    db.add(job); db.commit(); db.refresh(job)
    try:
        process_job.delay(job.id)
    except Exception:
        db.delete(job); db.commit()
        raise HTTPException(503, detail={"code": "QUEUE_UNAVAILABLE", "message": "Очередь временно недоступна."})
    return {"jobId": job.id, "status": job.status}

@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, detail={"code": "JOB_NOT_FOUND", "message": "Задача не найдена."})
    return {"jobId": job.id, "status": job.status, "progress": job.progress, "video": None, "clips": [], "error": job.error}

@app.get("/api/jobs/{job_id}/clips")
def get_clips(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, detail="Задача не найдена.")
    return {"clips": []}

@app.post("/api/jobs/{job_id}/retry", status_code=202)
def retry_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, detail="Задача не найдена.")
    job.status, job.progress, job.error = "queued", 0, None
    db.commit()
    process_job.delay(job.id)
    return {"jobId": job.id, "status": job.status}

@app.delete("/api/jobs/{job_id}", status_code=204)
def delete_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, detail="Задача не найдена.")
    db.delete(job); db.commit()
