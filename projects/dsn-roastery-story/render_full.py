#!/usr/bin/env python3
"""Deterministic 1920x1080 30fps renderer for the Full 3-Act DSN Roastery Story Video."""

import argparse
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

WS = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
ART = Path("/Users/apple/.gemini/antigravity/brain/efbcf6e3-d5d3-499f-891f-160d8ff80920")

HTML_PATH = WS / "full-video.html"
AUDIO_WAV = WS / "assets" / "full_audio_bodi" / "full-audio.wav"
TIMING_JSON = WS / "assets" / "full_audio_bodi" / "full_timing.json"
OUT_MP4 = WS / "dsn-roastery-story-full.mp4"
OUT_CS = WS / "full-contact-sheet.png"

WIDTH = 1920
HEIGHT = 1080
FPS = 30


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path)
    ]).decode().strip()
    return float(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--speed", type=float, default=1.0, help="Playback speed multiplier (e.g. 1.15)")
    parser.add_argument("--profile", type=str, default="bodi", choices=["bodi", "elevenlabs"], help="Audio profile")
    args = parser.parse_args()
    speed = args.speed
    profile = args.profile

    if profile == "elevenlabs":
        base_dir = WS / "assets" / "full_audio_elevenlabs"
        audio_wav = base_dir / "full-audio.wav"
        timing_json = base_dir / "full_timing.json"
        prefix = "dsn-roastery-story-full-elevenlabs"
        cs_prefix = "full-contact-sheet-elevenlabs"
    else:
        audio_wav = AUDIO_WAV
        timing_json = TIMING_JSON
        prefix = "dsn-roastery-story-full"
        cs_prefix = "full-contact-sheet"

    timing = json.loads(timing_json.read_text())
    orig_dur = float(timing["duration"])

    if abs(speed - 1.0) < 1e-6:
        audio_in = audio_wav
        out_mp4 = WS / f"{prefix}.mp4"
        out_cs = WS / f"{cs_prefix}.png"
        dur = orig_dur
    else:
        tag = f"x{speed:g}"
        audio_in = audio_wav.with_name(f"full-audio-{tag}.wav")
        out_mp4 = WS / f"{prefix}-{tag}.mp4"
        out_cs = WS / f"{cs_prefix}-{tag}.png"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(audio_wav),
            "-af", f"atempo={speed}",
            "-ar", "48000", "-ac", "2",
            str(audio_in)
        ], check=True)
        dur = probe_duration(audio_in)

    total_frames = int(math.ceil(dur * FPS))
    print(f"Rendering {total_frames} frames ({dur:.2f}s @ {FPS}fps, speed={speed:g}x) -> {out_mp4}", flush=True)

    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
        "-i", str(audio_in),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart",
        str(out_mp4)
    ]

    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(HTML_PATH.as_uri() + "?export=1", wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.evaluate("(cfg) => window.__setTiming(cfg)", timing)
        page.wait_for_timeout(300)

        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        for i in range(total_frames):
            t = min((i / FPS) * speed, orig_dur)
            page.evaluate("(t) => window.__seekToTime(t)", t)
            jpg = page.screenshot(type="jpeg", quality=96)
            proc.stdin.write(jpg)
            if (i + 1) % 150 == 0 or i == total_frames - 1:
                el = time.time() - t0
                fps_now = (i + 1) / max(0.1, el)
                eta = (total_frames - (i + 1)) / max(0.1, fps_now)
                print(f"  Frame {i+1:4d}/{total_frames} ({100*(i+1)/total_frames:5.1f}%) | elapsed {el:5.1f}s | ETA {eta:5.1f}s", flush=True)

        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="replace")
        ret = proc.wait()
        browser.close()
        if ret != 0:
            print("ffmpeg error:", err, file=sys.stderr)
            sys.exit(1)

    # Decode 16-frame 4x4 master contact sheet directly from encoded MP4
    subprocess.run([
        "ffmpeg", "-y", "-i", str(out_mp4),
        "-vf", f"fps=16/{dur:.3f},scale=640:-1,tile=4x4:padding=10:margin=10:color=0xe4e4e7",
        "-frames:v", "1", str(out_cs)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    shutil.copy2(out_cs, ART / out_cs.name)
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"SUCCESS: {out_mp4} ({mb:.2f} MB, {dur:.2f}s @ {FPS}fps, speed={speed:g}x, elapsed {time.time()-t0:.1f}s)")
    print(f"Contact sheet: {out_cs}")


if __name__ == "__main__":
    main()
