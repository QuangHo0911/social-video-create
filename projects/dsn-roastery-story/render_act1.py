#!/usr/bin/env python3
"""Deterministic 60fps renderer for Act 1 Motion Video Preview (with synced audio)."""

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

WS = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
ART = Path("/Users/apple/.gemini/antigravity/brain/efbcf6e3-d5d3-499f-891f-160d8ff80920")

HTML_PATH = WS / "act1-video.html"
AUDIO_WAV = WS / "assets" / "act1_audio_bodi" / "act1-audio.wav"
TIMING_JSON = WS / "assets" / "act1_audio_bodi" / "act1_timing.json"
OUT_MP4 = WS / "act1-preview.mp4"
OUT_CS = WS / "act1-contact-sheet.png"

WIDTH = 1920
HEIGHT = 1080
FPS = 30

def main():
    timing = json.loads(TIMING_JSON.read_text())
    dur = float(timing["duration"])
    total_frames = int(math.ceil(dur * FPS))
    print(f"Rendering {total_frames} frames ({dur:.2f}s @ {FPS}fps) -> {OUT_MP4}", flush=True)

    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
        "-i", str(AUDIO_WAV),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart",
        str(OUT_MP4)
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(HTML_PATH.as_uri() + "?export=1", wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(300)

        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        for i in range(total_frames):
            t = i / FPS
            page.evaluate("(t) => window.__seekToTime(t)", t)
            jpg = page.screenshot(type="jpeg", quality=96)
            proc.stdin.write(jpg)
            if i % 90 == 0 or i == total_frames - 1:
                print(f"  Frame {i+1}/{total_frames} (t={t:.2f}s)", flush=True)

        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="replace")
        ret = proc.wait()
        browser.close()
        if ret != 0:
            print("ffmpeg error:", err, file=sys.stderr)
            sys.exit(1)

    # Decode 12-frame contact sheet directly from encoded MP4 for visual verification
    subprocess.run([
        "ffmpeg", "-y", "-i", str(OUT_MP4),
        "-vf", f"fps=12/{dur:.3f},scale=640:-1,tile=4x3:padding=10:margin=10:color=0xe4e4e7",
        "-frames:v", "1", str(OUT_CS)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    shutil.copy2(OUT_CS, ART / "act1-contact-sheet.png")
    shutil.copy2(OUT_MP4, ART / "act1-preview.mp4")
    mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SUCCESS: {OUT_MP4} ({mb:.2f} MB, {dur:.2f}s @ {FPS}fps)")
    print(f"Contact sheet: {OUT_CS}")

if __name__ == "__main__":
    main()
