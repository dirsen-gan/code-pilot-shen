"""Generate PWA app icons.

Usage:
    python -m scripts.gen_icons

Produces static/icon-192.png and static/icon-512.png.
Tweak BRAND_C1/C2/LABEL below to rebrand.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"

BRAND_C1 = (79, 70, 229)    # indigo-600  (#4f46e5)
BRAND_C2 = (124, 58, 237)   # violet-600  (#7c3aed)
LABEL = "CP"
SIZES = (192, 512)

WINDOWS_FONT_CANDIDATES = [
    "C:/Windows/Fonts/segoeuib.ttf",   # Segoe UI Bold
    "C:/Windows/Fonts/arialbd.ttf",    # Arial Bold
    "C:/Windows/Fonts/arial.ttf",
]


def _load_font(px: int) -> ImageFont.FreeTypeFont:
    for path in WINDOWS_FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, px)
    return ImageFont.load_default()


def make_icon(size: int, out_path: Path) -> None:
    img = Image.new("RGB", (size, size))
    data: list[tuple[int, int, int]] = []
    for y in range(size):
        t = y / max(size - 1, 1)
        r = int(BRAND_C1[0] + (BRAND_C2[0] - BRAND_C1[0]) * t)
        g = int(BRAND_C1[1] + (BRAND_C2[1] - BRAND_C1[1]) * t)
        b = int(BRAND_C1[2] + (BRAND_C2[2] - BRAND_C1[2]) * t)
        data.extend([(r, g, b)] * size)
    img.putdata(data)

    draw = ImageDraw.Draw(img)
    font = _load_font(size // 2)
    bbox = draw.textbbox((0, 0), LABEL, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = (size - w) / 2 - bbox[0]
    y = (size - h) / 2 - bbox[1] - size * 0.02
    draw.text((x, y), LABEL, fill=(255, 255, 255), font=font)

    img.save(out_path, "PNG", optimize=True)
    print(f"  wrote {out_path.relative_to(ROOT)} ({size}x{size}, {out_path.stat().st_size // 1024} KB)")


def main() -> int:
    STATIC.mkdir(parents=True, exist_ok=True)
    for size in SIZES:
        make_icon(size, STATIC / f"icon-{size}.png")
    print("done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
