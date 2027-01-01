import re
from urllib.parse import urlparse, parse_qs

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}

class VideoUrlError(ValueError):
    pass

def extract_video_id(raw: str) -> str:
    try:
        p = urlparse(raw.strip())
        if p.scheme != "https" or p.hostname not in HOSTS or p.username or p.password or p.port:
            raise VideoUrlError("Используйте корректную HTTPS-ссылку YouTube.")
        host = (p.hostname or "").lower()
        if host == "youtu.be":
            candidate = p.path.strip("/").split("/")[0]
        elif p.path == "/watch":
            candidate = parse_qs(p.query).get("v", [""])[0]
        elif p.path.startswith("/shorts/"):
            parts = p.path.strip("/").split("/")
            candidate = parts[1] if len(parts) >= 2 else ""
        else:
            raise VideoUrlError("Поддерживаются ссылки watch, youtu.be и shorts.")
        if not VIDEO_ID.fullmatch(candidate):
            raise VideoUrlError("Некорректный ID YouTube-видео.")
        return candidate
    except (ValueError, TypeError):
        raise VideoUrlError("Некорректная ссылка YouTube.")
