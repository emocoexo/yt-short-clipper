"""
highlighter.py
Sends the transcript to an OpenAI-compatible chat completion endpoint
and asks it to propose short-form highlight segments as strict JSON.
"""

import json
from openai import OpenAI


SYSTEM_PROMPT = (
    "You are an expert short-form video editor. You will be given a timestamped "
    "transcript of a YouTube video. Identify the most engaging, self-contained "
    "segments that would work well as standalone YouTube Shorts (15 to 60 seconds each). "
    "Each segment must be a coherent moment (a complete thought, joke, story beat, or "
    "insight) with a natural start and end. Only use timestamps that appear in the "
    "transcript. Respond with STRICT JSON ONLY, no prose, no markdown fences, matching "
    "this schema: "
    '{"clips": [{"start": <seconds float>, "end": <seconds float>, "title": <string>, '
    '"reason": <short string>}]}'
)


def find_highlights(
    transcript_text: str,
    api_key: str,
    model: str = "gpt-4o-mini",
    base_url: str | None = None,
    max_clips: int = 5,
) -> list[dict]:
    """
    Args:
        transcript_text: formatted "[start-end] text" transcript lines.
        api_key: user-supplied API key (never hardcoded, never logged).
        model: model name, e.g. "gpt-4o-mini" or "gpt-4o".
        base_url: optional custom endpoint for OpenAI-compatible providers.
        max_clips: maximum number of highlight clips to request.

    Returns:
        List of dicts: {start, end, title, reason}
    """
    client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)

    user_prompt = (
        f"Transcript:\n{transcript_text}\n\n"
        f"Return at most {max_clips} clips, ranked from most to least engaging."
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )

    raw = response.choices[0].message.content.strip()
    # Defensive cleanup in case the model wraps output in markdown fences anyway.
    raw = raw.strip("`")
    if raw.lower().startswith("json"):
        raw = raw[4:].strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Model did not return valid JSON: {e}\nRaw output:\n{raw}")

    clips = data.get("clips", [])
    # Basic validation
    cleaned = []
    for c in clips:
        try:
            start = float(c["start"])
            end = float(c["end"])
            if end <= start:
                continue
            cleaned.append({
                "start": start,
                "end": end,
                "title": str(c.get("title", "Untitled clip")),
                "reason": str(c.get("reason", "")),
            })
        except (KeyError, ValueError, TypeError):
            continue

    return cleaned[:max_clips]
