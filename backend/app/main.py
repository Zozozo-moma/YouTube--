from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.config import settings
from app.db import Base, engine, get_db
from app.models import Job
from app.youtube import extract_video_id, VideoUrlError
from app.rate_limit import allow_request
from app.worker import process_job

Base.metadata.create_all(bind=engine)
app = FastAPI(title="ClipHunter API", version="0.1.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in settings.CORS_ORIGINS.split(",") if x.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

class CreateJob(BaseModel):
    url: str = Field(min_length=12, max_length=2048)
    rights_confirmed: bool = False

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
    ip = request.client.host if request.client else "unknown"
    if not allow_request(ip):
        raise HTTPException(429, detail={"code": "RATE_LIMITED", "message": "Лимит — 5 задач в час. Попробуйте позже."})
    job = Job(source_url=body.url, video_id=video_id, status="queued", progress=0, expires_at=datetime.now(timezone.utc) + timedelta(hours=settings.FILE_TTL_HOURS))
    db.add(job)
    db.commit()
    db.refresh(job)
    try:
        process_job.delay(job.id)
    except Exception:
        db.delete(job)
        db.commit()
        raise HTTPException(503, detail={"code": "QUEUE_UNAVAILABLE", "message": "Очередь временно недоступна."})
    return {"jobId": job.id, "status": job.status}

@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, detail={"code": "JOB_NOT_FOUND", "message": "Задача не найдена."})
    clips = [{"id": c.id, "start": c.start_sec, "end": c.end_sec, "duration": c.duration_sec, "title": c.title, "description": c.description, "score": c.score} for c in job.clips]
    video = None if not job.video else {"title": job.video.title, "duration": job.video.duration, "thumbnail": job.video.thumbnail, "channelTitle": job.video.channel_title}
    return {"jobId": job.id, "status": job.status, "progress": job.progress, "video": video, "clips": clips, "error": job.error}

@app.get("/api/jobs/{job_id}/clips")
def get_clips(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, detail="Задача не найдена.")
    return {"clips": [{"id": c.id, "start": c.start_sec, "end": c.end_sec, "duration": c.duration_sec, "title": c.title, "description": c.description, "score": c.score} for c in job.clips]}

@app.post("/api/jobs/{job_id}/retry", status_code=202)
def retry_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, detail="Задача не найдена.")
    job.status, job.progress, job.error = "queued", 0, None
    db.commit()
    try:
        process_job.delay(job.id)
    except Exception:
        raise HTTPException(503, detail="Очередь временно недоступна.")
    return {"jobId": job.id, "status": job.status}

@app.delete("/api/jobs/{job_id}", status_code=204)
def delete_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, detail="Задача не найдена.")
    db.delete(job)
    db.commit()
    return Response(status_code=204)
