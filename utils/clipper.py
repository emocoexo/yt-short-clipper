"""
clipper.py
Cuts highlight segments out of the source video using ffmpeg and
reformats them to a vertical 9:16 frame suitable for Shorts.
"""

import os
import subprocess
import shutil


def _ffmpeg_bin() -> str:
    """
    Looks for ffmpeg next to the executable first (portable "ffmpeg" folder,
    same convention as the original app), then falls back to PATH.
    """
    local_candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ffmpeg", "ffmpeg.exe"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ffmpeg", "ffmpeg"),
    ]
    for c in local_candidates:
        if os.path.isfile(c):
            return c

    found = shutil.which("ffmpeg")
    if found:
        return found

    raise RuntimeError(
        "ffmpeg not found. Put ffmpeg.exe in a 'ffmpeg' folder next to the app, "
        "or install ffmpeg and add it to PATH."
    )


def cut_clip(
    video_path: str,
    start: float,
    end: float,
    output_path: str,
    vertical: bool = True,
) -> str:
    """
    Cuts [start, end] from video_path into output_path.
    If vertical=True, crops/pads to a 9:16 frame (1080x1920) with a blurred
    background fill, similar to typical Shorts formatting.
    """
    ffmpeg = _ffmpeg_bin()
    duration = end - start

    if vertical:
        # Center-crop to 9:16 if source is wider, else blur-pad the background.
        vf = (
            "split=2[bg][fg];"
            "[bg]scale=1080:1920,boxblur=20:5,crop=1080:1920[bg2];"
            "[fg]scale=1080:-2[fg2];"
            "[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p"
        )
    else:
        vf = "format=yuv420p"

    cmd = [
        ffmpeg,
        "-y",
        "-ss", str(start),
        "-i", video_path,
        "-t", str(duration),
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "160k",
        output_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for clip {start}-{end}:\n{result.stderr[-2000:]}")

    return output_path
