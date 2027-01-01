import json
from openai import OpenAI
from app.config import settings

SYSTEM = """Ты редактор коротких видео. По метаданным и сегментам транскрипта выбери максимум 3 самостоятельных highlights по 60–90 секунд.
Ищи сильный hook в первые 3–5 секунд, эмоцию/конфликт/инсайт, кульминацию и завершение.
Не выдумывай факты и таймкоды; не обрывай предложения; избегай рекламы, пауз и воды.
Верни только JSON вида {"clips":[{"start":123.4,"end":198.4,"title":"...","description":"...","score":92,"hook":"...","reason":"..."}]}."""

def analyze(metadata: dict, segments: list[dict]) -> list[dict]:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("AI_NOT_CONFIGURED")
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    transcript = "\n".join(f"[{s['start']:.2f}-{s['end']:.2f}] {s['text']}" for s in segments)
    for attempt in range(2):
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            response_format={"type": "json_object"},
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": json.dumps({"metadata": metadata, "transcript": transcript, "min_seconds": settings.CLIP_MIN_SECONDS, "max_seconds": settings.CLIP_MAX_SECONDS, "max_clips": settings.MAX_CLIPS}, ensure_ascii=False)}
            ],
        )
        try:
            payload = json.loads(response.choices[0].message.content or "{}")
            clips = payload["clips"]
            if not isinstance(clips, list):
                raise ValueError("clips must be a list")
            return clips
        except (ValueError, KeyError, TypeError):
            if attempt:
                raise RuntimeError("AI_INVALID_JSON")
    return []
