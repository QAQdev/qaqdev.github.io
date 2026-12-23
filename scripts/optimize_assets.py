#!/usr/bin/env python3
"""Reusable asset optimization pipeline for this Jekyll homepage.

Generates Retina-ready WebP thumbnails under images/thumbs/ (and images/me-avatar.webp)
from high-resolution source images in images/. Safe to re-run anytime you add a new paper
figure or update your avatar/logos; skips unchanged files unless --force is passed.

Usage:
    python3 scripts/optimize_assets.py          # incremental optimization
    python3 scripts/optimize_assets.py --force  # rebuild all thumbnails
"""

import argparse
import os
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent

# (source_relpath, output_relpath, max_width_px, webp_quality)
ASSET_TARGETS = [
    ("images/me.jpg", "images/me-avatar.webp", 360, 80),
    ("images/diffusionpond-teaser.jpg", "images/thumbs/diffusionpond-teaser.webp", 720, 84),
    ("images/diffusionpond-method.png", "images/thumbs/diffusionpond-method.webp", 720, 90),
    ("images/llada-image-demo1.webp", "images/thumbs/llada-image-demo1.webp", 560, 74),
    ("images/llada-image-demo2.webp", "images/thumbs/llada-image-demo2.webp", 560, 74),
    ("images/twinflow.png", "images/thumbs/twinflow.webp", 720, 90),
    ("images/twinflow_qwen.jpg", "images/thumbs/twinflow_qwen.webp", 720, 80),
    ("images/adaptive.jpg", "images/thumbs/adaptive.webp", 720, 85),
    ("images/MSI.png", "images/thumbs/msi.webp", 600, 76),
    ("images/zju-logo.png", "images/thumbs/zju-logo.webp", 64, 92),
    ("images/westlake-logo.png", "images/thumbs/westlake-logo.webp", 64, 92),
    ("images/lab-logo.png", "images/thumbs/lab-logo.webp", 64, 92),
    ("images/android-chrome-512x512.png", "images/thumbs/oneko-icon.webp", 48, 90),
]


def optimize_one(src: Path, dst: Path, max_w: int, quality: int, force: bool) -> None:
    if not src.exists():
        print(f"[skip missing] {src.relative_to(ROOT)}")
        return
    if not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        print(f"[up-to-date]   {dst.relative_to(ROOT)}")
        return

    dst.parent.mkdir(parents=True, exist_ok=True)
    im = ImageOps.exif_transpose(Image.open(src))
    w, h = im.size
    if w > max_w:
        im = im.resize((max_w, round(h * (max_w / w))), Image.Resampling.LANCZOS)
    im.save(dst, format="WEBP", quality=quality, method=6)
    before_kb = src.stat().st_size / 1024
    after_kb = dst.stat().st_size / 1024
    print(f"[optimized]    {dst.relative_to(ROOT)} ({im.size[0]}x{im.size[1]}): {before_kb:.1f} KB -> {after_kb:.1f} KB")


def main() -> None:
    parser = argparse.ArgumentParser(description="Optimize site images into Retina WebP thumbnails.")
    parser.add_argument("--force", action="store_true", help="Re-encode all thumbnails even if up-to-date.")
    args = parser.parse_args()

    for src_rel, dst_rel, max_w, quality in ASSET_TARGETS:
        optimize_one(ROOT / src_rel, ROOT / dst_rel, max_w, quality, args.force)


if __name__ == "__main__":
    main()
