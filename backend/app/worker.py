from celery import Celery
from app.config import settings

celery = Celery("cliphunter", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery.conf.update(task_serializer="json", accept_content=["json"], result_serializer="json", timezone="UTC", task_acks_late=True, worker_prefetch_multiplier=1, task_time_limit=1800)

@celery.task(bind=True, autoretry_for=(ConnectionError, TimeoutError), retry_backoff=True, retry_kwargs={"max_retries": 3})
def process_job(self, job_id: str):
    # The media/transcript adapters are deliberately isolated. Never use cookies,
    # account credentials, age-gate bypasses, DRM workarounds or private-video access.
    from app.db import SessionLocal
    from app.models import Job
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job:
            return
        job.status, job.progress = "fetching_metadata", 10
        db.commit()
        job.status, job.progress = "fetching_transcript", 25
        db.commit()
        job.status, job.progress = "failed", 25
        job.error = {"code": "MEDIA_SOURCE_NOT_CONFIGURED", "message": "Подключите разрешённый источник медиаданных и транскрипта. Метаданные YouTube API не содержат видеофайл."}
        db.commit()
    finally:
        db.close()
