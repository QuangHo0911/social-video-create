#!/usr/bin/env python3
"""
Flood-fill Alpha Cutout Cleaner for Video Assets
Replaces naive brightness thresholding (which leaves rectangular studio halos) with:
  1. Border-sampled median background RGB estimation
  2. 4-edge BFS flood-fill using Euclidean RGB distance
  3. Gaussian feather + slight fringe tightening + tight alpha bounding-box crop
"""
import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def clean_cutout(src: Path, dst: Path, tol: float = 34.0, feather: float = 1.2, pad: int = 8) -> tuple[int, int]:
    img = Image.open(src).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3]

    # Sample 4 image edges to estimate exact studio backdrop color
    border = np.concatenate([
        rgb[0, :, :], rgb[-1, :, :], rgb[:, 0, :], rgb[:, -1, :]
    ], axis=0)
    bg_rgb = np.median(border, axis=0)

    dist = np.sqrt(np.sum((rgb - bg_rgb) ** 2, axis=2))
    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed flood-fill from all 4 outer borders
    for x in range(w):
        if dist[0, x] <= tol:
            bg_mask[0, x] = True
            q.append((0, x))
        if dist[h - 1, x] <= tol:
            bg_mask[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if dist[y, 0] <= tol and not bg_mask[y, 0]:
            bg_mask[y, 0] = True
            q.append((y, 0))
        if dist[y, w - 1] <= tol and not bg_mask[y, w - 1]:
            bg_mask[y, w - 1] = True
            q.append((y, w - 1))

    # BFS 4-connected flood-fill
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx]:
                if dist[ny, nx] <= tol:
                    bg_mask[ny, nx] = True
                    q.append((ny, nx))

    alpha = np.where(bg_mask, 0.0, 255.0).astype(np.uint8)
    alpha_img = Image.fromarray(alpha, mode="L")
    if feather > 0:
        alpha_img = alpha_img.filter(ImageFilter.GaussianBlur(radius=feather))
        a_np = np.array(alpha_img, dtype=np.float32)
        # Tighten soft halo fringe cleanly
        a_np = np.clip((a_np - 24.0) * (255.0 / 215.0), 0.0, 255.0).astype(np.uint8)
        alpha_img = Image.fromarray(a_np, mode="L")

    out = img.copy()
    out.putalpha(alpha_img)

    # Crop tightly to non-transparent bounding box with small safe padding
    bbox = out.getbbox()
    if bbox:
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(w, bbox[2] + pad)
        y1 = min(h, bbox[3] + pad)
        out = out.crop((x0, y0, x1, y1))

    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, format="PNG")
    return out.size


def main():
    p = argparse.ArgumentParser(description="Clean studio background from cutout image using 4-edge flood-fill alpha.")
    p.add_argument("--in", dest="src", required=True, help="Input image path")
    p.add_argument("--out", dest="dst", required=True, help="Output RGBA PNG path")
    p.add_argument("--tol", type=float, default=34.0, help="Euclidean RGB tolerance (default: 34.0)")
    p.add_argument("--feather", type=float, default=1.2, help="Edge Gaussian feather radius in px (default: 1.2)")
    p.add_argument("--pad", type=int, default=8, help="Transparent padding around cropped subject (default: 8)")
    args = p.parse_args()

    w, h = clean_cutout(Path(args.src), Path(args.dst), tol=args.tol, feather=args.feather, pad=args.pad)
    print(f"CLEAN CUTOUT OK: {args.dst} ({w}x{h} RGBA)")


if __name__ == "__main__":
    main()
