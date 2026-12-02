#!/usr/bin/env python3
"""Spock showcase stills. Leaves the other themes' gallery files alone."""

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PREVIEWS = DOCS / "previews"
FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")


def theme() -> dict:
    return json.loads((ROOT / "pack" / "spock" / "theme.json").read_text())


def rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[i : i + 2], 16) for i in (1, 3, 5))


def frame_image(doc: dict, index: int, scale: int) -> Image.Image:
    frame = doc["pixelArt"]["frames"][index]
    palette = doc["pixelArt"]["palette"]
    image = Image.new("RGB", (len(frame[0]), len(frame)), doc["terminal"]["background"])
    pixels = image.load()
    for y, row in enumerate(frame):
        for x, char in enumerate(row):
            pixels[x, y] = rgb(palette.get(char, doc["terminal"]["background"]))
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def font(size: int) -> ImageFont.ImageFont:
    if FONT.is_file():
        return ImageFont.truetype(str(FONT), size)
    return ImageFont.load_default()


def hero(doc: dict) -> None:
    image = Image.new("RGB", (1600, 500), "#0B1020")
    draw = ImageDraw.Draw(image)
    art = frame_image(doc, -1, 12)
    image.paste(art, (1600 - art.width - 36, (500 - art.height) // 2))
    draw.text((48, 150), "Spock", fill="#D6E4F0", font=font(72))
    draw.text((52, 250), "A bridge, a starfield, a salute.", fill="#7EB6D9", font=font(28))
    draw.text((52, 310), "Logic in a dark console", fill="#C4A574", font=font(22))
    image.save(DOCS / "hero.png")


def banner(doc: dict) -> None:
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    frame_image(doc, -1, 8).save(PREVIEWS / "spock-banner.png")
    wall = Image.open(ROOT / "pack" / "spock" / "assets" / "wallpaper.jpg").convert("RGB")
    left = int(wall.width * 0.58)
    wall.crop((left, 0, wall.width, wall.height)).resize((480, 270), Image.Resampling.LANCZOS).save(
        PREVIEWS / "spock-scene.jpg", "JPEG", quality=90
    )


def terminal(doc: dict) -> None:
    image = Image.new("RGB", (640, 360), "#070B12")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((16, 16, 624, 344), radius=12, fill="#0B1020")
    draw.ellipse((36, 32, 48, 44), fill="#E06B6B")
    draw.ellipse((56, 32, 68, 44), fill="#E6C36A")
    draw.ellipse((76, 32, 88, 44), fill="#7DCEA0")
    art = frame_image(doc, -1, 5)
    image.paste(art, ((640 - art.width) // 2, 64))
    body = font(16)
    draw.text((36, 250), "Spock   ·   logic is intact   ·   themes   ·   main   ·   12%", fill="#D6E4F0", font=body)
    draw.text((36, 286), "Raising the salute", fill="#7EB6D9", font=body)
    image.save(PREVIEWS / "terminal-spock.png")


def shader_still() -> None:
    width, height = 640, 360
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    for y in range(height):
        uvy = (y + 0.5) / height
        sky_r = 0.04 + 0.02 * uvy
        sky_g = 0.06 + 0.03 * uvy
        sky_b = 0.12 + 0.05 * uvy
        for x in range(width):
            uvx = (x + 0.5) / width
            cell_x = math.floor(uvx * 90.0)
            cell_y = math.floor(uvy * 50.0)
            n = math.sin(cell_x * 12.9898 + cell_y * 78.233) * 43758.5453
            n = n - math.floor(n)
            local_x = (uvx * 90.0) % 1.0 - 0.5
            local_y = (uvy * 50.0) % 1.0 - 0.5
            twinkle = 0.65 + 0.35 * math.sin(n * 20.0)
            dist = math.sqrt(local_x * local_x + local_y * local_y)
            star = max(0.0, min(1.0, (0.045 - dist) / 0.045)) * (1.0 if n >= 0.975 else 0.0) * twinkle
            pixels[x, y] = (
                int(max(0.0, min(1.0, sky_r + 0.28 * star)) * 255),
                int(max(0.0, min(1.0, sky_g + 0.34 * star)) * 255),
                int(max(0.0, min(1.0, sky_b + 0.42 * star)) * 255),
            )
    image.save(PREVIEWS / "spock-shader.png")


def main() -> None:
    doc = theme()
    hero(doc)
    banner(doc)
    terminal(doc)
    shader_still()
    print("wrote spock showcase stills")


if __name__ == "__main__":
    main()
