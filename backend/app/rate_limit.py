import hashlib
from redis import Redis
from app.config import settings

redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)

def allow_request(ip: str) -> bool:
    # Hash the IP before using it as a Redis key; never persist raw addresses.
    key = "cliphunter:rate:" + hashlib.sha256(ip.encode()).hexdigest()
    try:
        count = redis_client.incr(key)
        if count == 1:
            redis_client.expire(key, 3600)
        return count <= settings.RATE_LIMIT_JOBS_PER_HOUR
    except Exception:
        # Fail closed when the limiter is unavailable.
        return False
