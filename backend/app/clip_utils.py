def normalize_clips(clips: list[dict], video_duration: float, minimum: int = 60, maximum: int = 90, limit: int = 3) -> list[dict]:
    candidates = []
    for item in clips:
        try:
            start, end = max(0.0, float(item["start"])), min(video_duration, float(item["end"]))
            if end - start < minimum:
                end = min(video_duration, start + minimum)
            if end - start > maximum:
                end = start + maximum
            if not minimum <= end - start <= maximum:
                continue
            candidates.append({**item, "start": round(start, 2), "end": round(end, 2), "score": max(0, min(100, int(item.get("score", 0))))})
        except (KeyError, TypeError, ValueError):
            continue
    candidates.sort(key=lambda x: x["score"], reverse=True)
    result = []
    for c in candidates:
        overlap = False
        for r in result:
            intersection = max(0, min(c["end"], r["end"]) - max(c["start"], r["start"]))
            if intersection / min(c["end"] - c["start"], r["end"] - r["start"]) > 0.30:
                overlap = True
                break
        if not overlap:
            result.append(c)
        if len(result) >= limit:
            break
    return result
