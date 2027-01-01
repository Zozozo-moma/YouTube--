from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    DATABASE_URL: str = "sqlite:///./cliphunter.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4.1-mini"
    YOUTUBE_API_KEY: str = ""
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""
    S3_BUCKET: str = "cliphunter"
    S3_REGION: str = "us-east-1"
    CORS_ORIGINS: str = "http://localhost:3000"
    MAX_VIDEO_DURATION_SECONDS: int = 7200
    CLIP_MIN_SECONDS: int = 60
    CLIP_MAX_SECONDS: int = 90
    MAX_CLIPS: int = 3
    FILE_TTL_HOURS: int = 24
    RATE_LIMIT_JOBS_PER_HOUR: int = 5
    WORK_DIR: str = "/tmp/cliphunter"

settings = Settings()
