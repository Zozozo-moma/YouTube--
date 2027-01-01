import asyncio
from celery import Celery
from app.config import settings

celery = Celery("cliphunter", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery.conf.update(task_serializer="json", accept_content=["json"], result_serializer="json", timezone="UTC", task_acks_late=True, worker_prefetch_multiplier=1, task_time_limit=1800)

@celery.task(bind=True, autoretry_for=(ConnectionError, TimeoutError), retry_backoff=True, retry_kwargs={"max_retries": 3})
def process_job(self, job_id: str):
    from app.db import SessionLocal
    from app.models import Job, Video
    from app.youtube_metadata import fetch_metadata, MetadataError

    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job:
            return
        job.status, job.progress, job.error = "fetching_metadata", 10, None
        db.commit()

        metadata = asyncio.run(fetch_metadata(job.video_id))
        existing = db.query(Video).filter(Video.job_id == job.id).first()
        if existing:
            db.delete(existing)
            db.flush()
        db.add(Video(job_id=job.id, title=metadata["title"], channel_title=metadata["channelTitle"], duration=metadata["duration"], thumbnail=metadata["thumbnail"]))
        db.commit()

        job.status, job.progress = "fetching_transcript", 25
        db.commit()

        # Deliberately fail closed until an authorized media/transcript provider
        # is configured. YouTube Data API returns metadata, not media bytes.
        job.status, job.progress = "failed", 25
        job.error = {
            "code": "MEDIA_SOURCE_NOT_CONFIGURED",
            "message": "Метаданные получены. Для нарезки подключите разрешённый источник видео и субтитров; YouTube Data API не предоставляет видеофайл."
        }
        db.commit()
    except MetadataError as exc:
        job = db.get(Job, job_id)
        if job:
            code = str(exc)
            messages = {
                "VIDEO_UNAVAILABLE": "Видео не найдено или недоступно.",
                "VIDEO_NOT_PUBLIC": "Доступны только публичные видео.",
                "VIDEO_TOO_SHORT": "Видео слишком короткое для нарезки.",
                "VIDEO_TOO_LONG": "Видео превышает максимально допустимую длительность.",
                "YOUTUBE_API_NOT_CONFIGURED": "Не настроен YouTube Data API.",
            }
            job.status, job.progress = "failed", 0
            job.error = {"code": code, "message": messages.get(code, "Не удалось получить информацию о видео.")}
            db.commit()
    except Exception:
        job = db.get(Job, job_id)
        if job:
            job.status, job.progress = "failed", 0
            job.error = {"code": "PROCESSING_FAILED", "message": "Не удалось обработать задачу. Попробуйте позже."}
            db.commit()
        raise
    finally:
        db.close()
