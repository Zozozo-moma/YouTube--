import pytest
from app.youtube import extract_video_id, VideoUrlError

@pytest.mark.parametrize("url", [
    "https://www.youtube.com/watch?v=abcdefghijk",
    "https://youtu.be/abcdefghijk",
    "https://www.youtube.com/shorts/abcdefghijk",
    "https://m.youtube.com/watch?v=abcdefghijk",
])
def test_valid_urls(url):
    assert extract_video_id(url) == "abcdefghijk"

@pytest.mark.parametrize("url", [
    "http://youtube.com/watch?v=abcdefghijk",
    "https://evil.example/watch?v=abcdefghijk",
    "file:///etc/passwd",
    "https://localhost/watch?v=abcdefghijk",
    "https://youtube.com/watch?v=bad",
])
def test_invalid_urls(url):
    with pytest.raises(VideoUrlError):
        extract_video_id(url)
