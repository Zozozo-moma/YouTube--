from app.clip_utils import normalize_clips

def test_clips_are_limited_and_valid():
    items = [{"start": 10, "end": 90, "title": "a", "score": 90}, {"start": 12, "end": 92, "title": "b", "score": 80}, {"start": 200, "end": 270, "title": "c", "score": 70}]
    result = normalize_clips(items, 1000)
    assert len(result) == 2
    assert all(60 <= x["end"] - x["start"] <= 90 for x in result)
