"""
downloader.py
Handles downloading a YouTube video (video file + auto/manual subtitles)
using yt-dlp, optionally authenticated via a cookies.txt file.
"""

import os
import glob
import yt_dlp


def download_video(url: str, cookies_path: str | None, output_dir: str) -> dict:
    """
    Downloads a YouTube video and its subtitles (if available).

    Args:
        url: YouTube video URL.
        cookies_path: Path to a Netscape-format cookies.txt file, or None.
        output_dir: Directory to save the downloaded files into.

    Returns:
        dict with keys: video_path, subtitle_path (or None), info (yt-dlp info dict)
    """
    os.makedirs(output_dir, exist_ok=True)

    outtmpl = os.path.join(output_dir, "%(id)s.%(ext)s")

    ydl_opts = {
        "outtmpl": outtmpl,
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["en", "id", "en.*", "id.*"],
        "subtitlesformat": "vtt",
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }

    if cookies_path:
        ydl_opts["cookiefile"] = cookies_path

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

    video_id = info.get("id")
    # Find the actual downloaded video file (extension may vary before merge).
    candidates = glob.glob(os.path.join(output_dir, f"{video_id}.*"))
    video_path = None
    subtitle_path = None

    for path in candidates:
        if path.endswith(".vtt"):
            # Prefer English, else any subtitle found.
            if subtitle_path is None or ".en" in path:
                subtitle_path = path
        elif path.split(".")[-1] in ("mp4", "mkv", "webm"):
            video_path = path

    if video_path is None:
        raise RuntimeError("Video file not found after download. Check the URL/cookies.")

    return {
        "video_path": video_path,
        "subtitle_path": subtitle_path,
        "info": info,
    }
