"""
app.py
YT Short Clipper (open-source Python edition)

Desktop GUI: paste a public YouTube URL, optionally provide a cookies.txt
file (for age-restricted / members-only / region-locked videos), provide
your own OpenAI-compatible API key, and it will:
  1. Download the video with yt-dlp
  2. Pull/parse its transcript
  3. Ask the AI model to find engaging highlight segments
  4. Cut each segment into a vertical Short with ffmpeg

Everything runs locally. Your cookies and API key are only ever sent to:
  - YouTube itself (via yt-dlp, to authenticate the download)
  - The AI API endpoint you configure (to analyze the transcript text only)
Nothing is sent anywhere else. Read the source if you want to verify this.
"""

import os
import sys
import threading
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.downloader import download_video
from utils.transcript import parse_vtt, transcript_to_prompt_text
from utils.highlighter import find_highlights
from utils.clipper import cut_clip

APP_TITLE = "YT Short Clipper (Open Source Edition)"
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "YTShortClipper_Output")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("640x560")
        self.resizable(False, False)

        self.cookies_path = tk.StringVar()
        self.url_var = tk.StringVar()
        self.api_key_var = tk.StringVar()
        self.base_url_var = tk.StringVar()
        self.model_var = tk.StringVar(value="gpt-4o-mini")
        self.max_clips_var = tk.IntVar(value=5)
        self.vertical_var = tk.BooleanVar(value=True)

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="YouTube URL (public video):").pack(anchor="w", **pad)
        ttk.Entry(frm, textvariable=self.url_var, width=80).pack(fill="x", **pad)

        cookie_row = ttk.Frame(frm)
        cookie_row.pack(fill="x", **pad)
        ttk.Label(cookie_row, text="cookies.txt (optional):").pack(side="left")
        ttk.Entry(cookie_row, textvariable=self.cookies_path, width=48).pack(
            side="left", padx=6
        )
        ttk.Button(cookie_row, text="Browse", command=self._browse_cookies).pack(side="left")

        ttk.Separator(frm).pack(fill="x", pady=10)

        ttk.Label(frm, text="AI Provider Base URL (leave blank for OpenAI):").pack(
            anchor="w", **pad
        )
        ttk.Entry(frm, textvariable=self.base_url_var, width=80).pack(fill="x", **pad)

        ttk.Label(frm, text="API Key:").pack(anchor="w", **pad)
        ttk.Entry(frm, textvariable=self.api_key_var, width=80, show="*").pack(fill="x", **pad)

        model_row = ttk.Frame(frm)
        model_row.pack(fill="x", **pad)
        ttk.Label(model_row, text="Model:").pack(side="left")
        ttk.Entry(model_row, textvariable=self.model_var, width=24).pack(side="left", padx=6)

        ttk.Label(model_row, text="Max clips:").pack(side="left", padx=(20, 0))
        ttk.Spinbox(model_row, from_=1, to=10, textvariable=self.max_clips_var, width=5).pack(
            side="left", padx=6
        )

        ttk.Checkbutton(
            frm, text="Format clips as vertical 9:16 (Shorts)", variable=self.vertical_var
        ).pack(anchor="w", **pad)

        ttk.Separator(frm).pack(fill="x", pady=10)

        self.run_btn = ttk.Button(frm, text="Process Video", command=self._start)
        self.run_btn.pack(**pad)

        self.log = tk.Text(frm, height=14, width=78, state="disabled")
        self.log.pack(**pad)

    def _browse_cookies(self):
        path = filedialog.askopenfilename(
            title="Select cookies.txt", filetypes=[("Text files", "*.txt")]
        )
        if path:
            self.cookies_path.set(path)

    def _log(self, msg: str):
        self.log.configure(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")
        self.update_idletasks()

    def _start(self):
        if not self.url_var.get().strip():
            messagebox.showerror("Missing URL", "Please paste a YouTube URL first.")
            return
        if not self.api_key_var.get().strip():
            messagebox.showerror("Missing API key", "Please enter your AI API key.")
            return

        self.run_btn.configure(state="disabled")
        threading.Thread(target=self._run_pipeline, daemon=True).start()

    def _run_pipeline(self):
        try:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            self._log("Downloading video...")

            cookies = self.cookies_path.get().strip() or None
            result = download_video(self.url_var.get().strip(), cookies, OUTPUT_DIR)
            self._log(f"Downloaded: {result['video_path']}")

            if not result["subtitle_path"]:
                self._log(
                    "No subtitles found for this video — AI highlight detection "
                    "needs a transcript, so this video can't be processed automatically."
                )
                return

            self._log("Parsing transcript...")
            lines = parse_vtt(result["subtitle_path"])
            prompt_text = transcript_to_prompt_text(lines)

            self._log("Asking AI to find highlight segments...")
            clips = find_highlights(
                transcript_text=prompt_text,
                api_key=self.api_key_var.get().strip(),
                model=self.model_var.get().strip() or "gpt-4o-mini",
                base_url=self.base_url_var.get().strip() or None,
                max_clips=self.max_clips_var.get(),
            )

            if not clips:
                self._log("AI did not return any usable clips.")
                return

            self._log(f"Found {len(clips)} candidate clips. Cutting...")
            for i, clip in enumerate(clips, start=1):
                out_name = f"clip_{i:02d}.mp4"
                out_path = os.path.join(OUTPUT_DIR, out_name)
                self._log(
                    f"  [{i}] {clip['start']:.1f}s - {clip['end']:.1f}s "
                    f"'{clip['title']}' -> {out_name}"
                )
                cut_clip(
                    result["video_path"],
                    clip["start"],
                    clip["end"],
                    out_path,
                    vertical=self.vertical_var.get(),
                )

            self._log(f"\nDone! Clips saved to: {OUTPUT_DIR}")

        except Exception as e:
            self._log(f"ERROR: {e}")
            self._log(traceback.format_exc())
        finally:
            self.run_btn.configure(state="normal")


if __name__ == "__main__":
    App().mainloop()
