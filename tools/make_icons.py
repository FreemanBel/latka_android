#!/usr/bin/env python3
"""Generate the status-bar and launcher icons.

Requires Pillow and DejaVu Sans Bold. Run from the repository root:

    python3 tools/make_icons.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GLYPH = "Ł"
BACKGROUND = (43, 74, 125, 255)  # #2B4A7D
FOREGROUND = (255, 255, 255, 255)

STATUS = {"mdpi": 24, "hdpi": 36, "xhdpi": 48, "xxhdpi": 72, "xxxhdpi": 96}
LAUNCHER = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}


def render(size: int, supersample: int = 4) -> Image.Image:
    side = size * supersample
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (0, 0, side - 1, side - 1), radius=int(side * 0.22), fill=BACKGROUND
    )
    font = ImageFont.truetype(FONT, int(side * 0.62))
    draw.text(
        (side / 2, side / 2 + side * 0.02),
        GLYPH,
        font=font,
        fill=FOREGROUND,
        anchor="mm",
    )
    return image.resize((size, size), Image.LANCZOS)


def main() -> None:
    for kind, sizes, name in (
        ("drawable", STATUS, "ic_status_latka.png"),
        ("mipmap", LAUNCHER, "ic_launcher.png"),
    ):
        for density, size in sizes.items():
            out = ROOT / "app" / "res" / f"{kind}-{density}" / name
            out.parent.mkdir(parents=True, exist_ok=True)
            render(size).save(out, optimize=True)
            print(f"{out.relative_to(ROOT)}: {size}x{size}")


if __name__ == "__main__":
    main()
