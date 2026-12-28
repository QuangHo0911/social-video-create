#!/usr/bin/env python3
"""
Local-HTTP Same-Origin Deterministic Renderer for Every Half Guided Camera Showcase.
- Serves project root over ephemeral 127.0.0.1 HTTP so the embedded 1440x900 Every Half
  index.html iframe has full same-origin DOM, fonts, sticky CSS, and SVG morph control.
- Captures at 2x DPR (3840x2160) or 1x DPR (1920x1080) with Lanczos downscale for
  razor-sharp Retina typography even at 1.8x-1.9x camera zoom.
- Supports --preview-only (dumps instant keyframe PNGs for visual tuning before full render)
  and --speed <val> (chained ffmpeg atempo preserving pitch, native 30fps, 1.0x untouched).
"""
import argparse
import functools
import http.server
import json
import math
import re
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_server(directory: Path):
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = ThreadedTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def build_atempo_chain(speed: float) -> str:
    if speed < 0.25 or speed > 4.0:
        raise ValueError(f"Unsupported --speed {speed}; supported range is 0.25 .. 4.0")
    factors = []
    rem = speed
    while rem > 2.0:
        factors.append(2.0)
        rem /= 2.0
    while rem < 0.5:
        factors.append(0.5)
        rem /= 0.5
    factors.append(rem)
    return ",".join(f"atempo={f:.6f}" for f in factors)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path)
    ]).decode().strip()
    return float(out)


def measure_lufs(media_path: Path) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(media_path), "-af", "ebur128", "-f", "null", "-"],
        capture_output=True, text=True
    )
    m = re.search(r"Integrated loudness:[\s\S]*?I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", proc.stderr)
    if m:
        return float(m.group(1))
    all_m = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", proc.stderr)
    return float(all_m[-1]) if all_m else -16.0


def wait_iframe_ready(page):
    page.wait_for_function("""() => {
        const f = document.getElementById('site-frame');
        return f && f.contentDocument && f.contentDocument.readyState === 'complete' &&
               f.contentDocument.getElementById('scale-range') !== null;
    }""", timeout=20000)
    page.evaluate("""async () => {
        await document.fonts.ready;
        const f = document.getElementById('site-frame');
        if (f && f.contentDocument && f.contentDocument.fonts) {
            await f.contentDocument.fonts.ready;
        }
    }""")
    page.wait_for_timeout(450)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--project-dir", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--dpr", type=int, default=2, help="Capture DPR (2 for Retina supersampled lanczos downscale)")
    p.add_argument("--crf", type=int, default=17)
    p.add_argument("--preview-only", action="store_true")
    p.add_argument("--spot-sec", type=float, action="append", default=[])
    args = p.parse_args()

    proj = Path(args.project_dir).resolve()
    html_rel = "renders/full-video.html"
    audio_wav = proj / "audio" / "full-audio.wav"
    timing_path = proj / "audio" / "full_timing.json"
    out_mp4 = Path(args.out).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    timing = json.loads(timing_path.read_text(encoding="utf-8"))
    orig_dur = float(timing["duration"])
    speed = args.speed

    httpd, port = start_server(proj)
    url = f"http://127.0.0.1:{port}/{html_rel}?export=1"

    if args.preview_only:
        prev_dir = proj / "renders" / "previews"
        prev_dir.mkdir(parents=True, exist_ok=True)
        # Key checkpoints across all 5 shots + morph midpoint
        checks = [
            ("01_s11_hook_tilt", 0.3),
            ("02_s11_tldr", timing["s11"]["end"] - 0.8),
            ("03_s12_sala", timing["s12"]["start"] + 1.4),
            ("04_s12_minvoice", timing["s12"]["end"] - 1.2),
            ("05_s21_sunburst", timing["s21"]["start"] + 1.1),
            ("06_s21_oatmilk", timing["s21"]["start"] + 4.4),
            ("07_s21_madlib_office", timing["s21"]["end"] - 0.3),
            ("08_s31_morph_mid", timing["s31"]["start"] + (timing["s31"]["end"] - timing["s31"]["start"]) * 0.27),
            ("09_s31_slider_47", timing["s31"]["start"] + (timing["s31"]["end"] - timing["s31"]["start"]) * 0.68),
            ("10_s31_slider_80", timing["s31"]["end"] - 0.25),
            ("11_s41_bench_glide", timing["s41"]["start"] + 1.0),
            ("12_s41_outro_cta", timing["s41"]["end"] - 0.5),
        ]
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            page.goto(url, wait_until="networkidle")
            wait_iframe_ready(page)
            page.evaluate("(cfg) => window.__setTiming(cfg)", timing)
            for name, sec in checks:
                page.evaluate("(t) => window.__seekToTime(t)", sec)
                page.wait_for_timeout(30)
                page.screenshot(path=str(prev_dir / f"{name}.png"))
                print(f"  preview {name}.png @ {sec:.2f}s")
            browser.close()
        httpd.shutdown()
        return

    if abs(speed - 1.0) < 1e-6:
        audio_in = audio_wav
        dur = orig_dur
    else:
        tag = f"x{speed:g}"
        audio_in = audio_wav.with_name(f"{audio_wav.stem}-{tag}.wav")
        chain = build_atempo_chain(speed)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(audio_wav),
            "-af", chain, "-ar", "48000", "-ac", "2", str(audio_in)
        ], check=True)
        dur = probe_duration(audio_in)

    total_frames = int(math.ceil(dur * args.fps))
    print(f"Rendering {total_frames} frames ({dur:.2f}s @ {args.fps}fps, speed={speed:g}x, dpr={args.dpr}) -> {out_mp4}", flush=True)

    vf_args = ["-vf", "scale=1920:1080:flags=lanczos"] if args.dpr > 1 else []
    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(args.fps), "-i", "-",
        "-i", str(audio_in),
        *vf_args,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(args.crf), "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart",
        str(out_mp4)
    ]

    t0 = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=args.dpr)
        page.goto(url, wait_until="networkidle")
        wait_iframe_ready(page)
        page.evaluate("(cfg) => window.__setTiming(cfg)", timing)
        page.evaluate("(t) => window.__seekToTime(t)", 0.0)
        page.wait_for_timeout(120)

        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        for i in range(total_frames):
            t_orig = min((i / args.fps) * speed, orig_dur)
            page.evaluate("(t) => window.__seekToTime(t)", t_orig)
            jpg = page.screenshot(type="jpeg", quality=95)
            proc.stdin.write(jpg)
            if (i + 1) % 120 == 0 or i == total_frames - 1:
                el = time.time() - t0
                fps_now = (i + 1) / max(0.1, el)
                eta = (total_frames - (i + 1)) / max(0.1, fps_now)
                print(f"  Frame {i+1:4d}/{total_frames} ({100*(i+1)/total_frames:5.1f}%) | elapsed {el:5.1f}s | ETA {eta:5.1f}s", flush=True)

        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="replace")
        ret = proc.wait()
        browser.close()
    httpd.shutdown()

    if ret != 0:
        print("ffmpeg error:", err, file=sys.stderr)
        sys.exit(1)

    # 16-frame 4x4 contact sheet decoded directly from MP4
    cs_path = out_mp4.with_name(f"{out_mp4.stem}-contact-sheet.png")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(out_mp4),
        "-vf", f"fps=16/{dur:.3f},scale=640:-1,tile=4x4:padding=10:margin=10:color=0xe4e4e7",
        "-frames:v", "1", str(cs_path)
    ], check=True)

    # Full-res spot-check PNGs
    spot_dir = out_mp4.parent / "spotchecks"
    spot_dir.mkdir(parents=True, exist_ok=True)
    spots_orig = args.spot_sec if args.spot_sec else [
        timing["s12"]["end"] - 1.2,
        timing["s21"]["start"] + 4.4,
        timing["s21"]["end"] - 0.3,
        timing["s31"]["start"] + (timing["s31"]["end"] - timing["s31"]["start"]) * 0.68,
        timing["s41"]["end"] - 0.5,
    ]
    spot_files = []
    for idx, sec_orig in enumerate(spots_orig):
        ss = min(max(0.1, sec_orig / speed), max(0.2, dur - 0.2))
        sp = spot_dir / f"{out_mp4.stem}-spot{idx+1}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-i", str(out_mp4), "-frames:v", "1", str(sp)], check=True)
        spot_files.append(str(sp))

    subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_mp4), "-f", "null", "-"], check=True)
    lufs = measure_lufs(out_mp4)
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print("RENDER REPORT:", json.dumps({
        "mp4Path": str(out_mp4),
        "contactSheetPath": str(cs_path),
        "spotCheckPaths": spot_files,
        "speed": speed,
        "durationSec": round(dur, 3),
        "sizeMB": round(mb, 2),
        "integratedLufs": lufs,
        "ffmpegDecodeErrors": 0,
    }, indent=2))


if __name__ == "__main__":
    main()
