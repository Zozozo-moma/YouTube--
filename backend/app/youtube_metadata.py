import httpx
import isodate
from app.config import settings

class MetadataError(RuntimeError):
    pass

async def fetch_metadata(video_id: str) -> dict:
    if not settings.YOUTUBE_API_KEY:
        raise MetadataError("YOUTUBE_API_NOT_CONFIGURED")
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {"part": "snippet,contentDetails,status", "id": video_id, "key": settings.YOUTUBE_API_KEY}
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()
    items = payload.get("items", [])
    if not items:
        raise MetadataError("VIDEO_UNAVAILABLE")
    item = items[0]
    if item.get("status", {}).get("privacyStatus") != "public":
        raise MetadataError("VIDEO_NOT_PUBLIC")
    snippet, details = item["snippet"], item["contentDetails"]
    duration = float(isodate.parse_duration(details["duration"]).total_seconds())
    if duration < 60:
        raise MetadataError("VIDEO_TOO_SHORT")
    if duration > settings.MAX_VIDEO_DURATION_SECONDS:
        raise MetadataError("VIDEO_TOO_LONG")
    return {"videoId": video_id, "title": snippet["title"], "channelTitle": snippet["channelTitle"], "description": snippet.get("description", ""), "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""), "publishedAt": snippet.get("publishedAt"), "duration": duration, "captionFlag": details.get("caption") == "true"}
