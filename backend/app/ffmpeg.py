import subprocess
from pathlib import Path

def cut_clip(source: str, target: str, start: float, end: float, vertical: bool = False) -> str:
    duration = end - start
    if not 60 <= duration <= 90:
        raise ValueError("CLIP_DURATION_OUT_OF_RANGE")
    args = ["ffmpeg", "-nostdin", "-y", "-ss", str(start), "-i", source, "-t", str(duration)]
    if vertical:
        graph = "[0:v]split=2[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[blur];[fg]scale=1080:1920:force_original_aspect_ratio=decrease[front];[blur][front]overlay=(W-w)/2:(H-h)/2[v]"
        args += ["-filter_complex", graph, "-map", "[v]", "-map", "0:a?"]
    else:
        args += ["-map", "0:v:0", "-map", "0:a?"]
    args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", target]
    result = subprocess.run(args, capture_output=True, text=True, timeout=600, check=False)
    if result.returncode or not Path(target).is_file():
        raise RuntimeError("FFMPEG_FAILED")
    return target
