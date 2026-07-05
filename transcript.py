"""
transcript.py
Parses a .vtt subtitle file into a clean, timestamped transcript
that can be handed to the AI model for highlight detection.
"""

import re
from dataclasses import dataclass


@dataclass
class TranscriptLine:
    start: float  # seconds
    end: float    # seconds
    text: str


def _ts_to_seconds(ts: str) -> float:
    # Formats like 00:01:23.456 or 00:01:23,456
    ts = ts.replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 3:
        h, m, s = parts
    else:
        h = "0"
        m, s = parts
    return int(h) * 3600 + int(m) * 60 + float(s)


def parse_vtt(path: str) -> list[TranscriptLine]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    # Remove WEBVTT header and style blocks
    blocks = re.split(r"\n\s*\n", content)
    lines: list[TranscriptLine] = []
    tag_re = re.compile(r"<[^>]+>")

    for block in blocks:
        m = re.search(
            r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})",
            block,
        )
        if not m:
            continue
        start = _ts_to_seconds(m.group(1))
        end = _ts_to_seconds(m.group(2))

        text_lines = block[m.end():].strip().splitlines()
        text = " ".join(tag_re.sub("", t).strip() for t in text_lines if t.strip())
        text = text.strip()
        if not text:
            continue

        # Deduplicate consecutive identical/near-identical auto-caption lines
        if lines and lines[-1].text == text:
            lines[-1].end = end
            continue

        lines.append(TranscriptLine(start=start, end=end, text=text))

    return lines


def transcript_to_prompt_text(lines: list[TranscriptLine], max_chars: int = 15000) -> str:
    """
    Formats transcript lines as `[start-end] text` for feeding to the LLM,
    truncated to a safe character budget.
    """
    out = []
    total = 0
    for line in lines:
        entry = f"[{line.start:.1f}-{line.end:.1f}] {line.text}"
        total += len(entry) + 1
        if total > max_chars:
            break
        out.append(entry)
    return "\n".join(out)
