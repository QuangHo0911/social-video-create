#!/usr/bin/env python3
"""
Static Storyboard PNG & Composite Board Renderer
Captures every <section class="shot-frame" data-shot-id="..."> at exact WxH and tiles a clean review board.
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright


def main():
    p = argparse.ArgumentParser(description="Render per-shot PNGs and a composite review board from a static storyboard HTML.")
    p.add_argument("--html", required=True, help="Path to actN-storyboard.html")
    p.add_argument("--out-dir", required=True, help="Output directory for PNGs")
    p.add_argument("--prefix", required=True, help="Filename prefix (e.g. act1)")
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--height", type=int, default=1080)
    args = p.parse_args()

    html_path = Path(args.html).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    shot_pngs = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
        page.goto(html_path.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(350)

        frames = page.locator(".shot-frame")
        count = frames.count()
        if count == 0:
            raise SystemExit(f"ERROR: No .shot-frame elements found in {html_path}")

        for idx in range(count):
            loc = frames.nth(idx)
            sid = loc.get_attribute("data-shot-id") or f"shot_{idx+1}"
            out_png = out_dir / f"{args.prefix}-shot-{sid}.png"
            loc.screenshot(path=str(out_png))
            shot_pngs.append({"shotId": sid, "pngPath": str(out_png)})
        browser.close()

    # Compose 2-column (or 1-row for <=3) crisp review board
    cols = 2 if len(shot_pngs) >= 4 else len(shot_pngs)
    rows = math.ceil(len(shot_pngs) / cols)
    tw, th = (960, int(960 * args.height / args.width))
    pad = 24
    board = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (244, 244, 245))
    for i, item in enumerate(shot_pngs):
        im = Image.open(item["pngPath"]).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        board.paste(im, (pad + c * (tw + pad), pad + r * (th + pad)))

    board_path = out_dir / f"{args.prefix}-board.png"
    board.save(board_path, format="PNG")
    print(json.dumps({"boardPngPath": str(board_path), "shots": shot_pngs}, indent=2))


if __name__ == "__main__":
    main()
