#!/usr/bin/env python3
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / "pack"


def save(theme_id: str, bg: tuple[int, int, int], draw_fn) -> None:
    image = Image.new("RGB", (2560, 1440), bg)
    draw_fn(ImageDraw.Draw(image))
    path = ROOT / theme_id / "assets" / "wallpaper.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "JPEG", quality=90)


def paint_spock(image: Image.Image) -> None:
    """Bridge scene on the right. The left 40% stays the dark field."""
    draw = ImageDraw.Draw(image)
    for index in range(220):
        x = 1100 + (index * 53) % 420
        y = (index * 97) % 1400
        draw.point((x, y), fill=(120, 150, 180) if index % 7 == 0 else (70, 90, 120))
    theme = json.loads((ROOT / "spock" / "theme.json").read_text())
    frame = theme["pixelArt"]["frames"][-1]
    palette = theme["pixelArt"]["palette"]
    scale = 12
    art = Image.new("RGB", (len(frame[0]), len(frame)), (11, 16, 32))
    pixels = art.load()
    for y, row in enumerate(frame):
        for x, char in enumerate(row):
            color = palette.get(char, "#0B1020")
            pixels[x, y] = tuple(int(color[i : i + 2], 16) for i in (1, 3, 5))
    image.paste(art.resize((len(frame[0]) * scale, len(frame) * scale), Image.Resampling.NEAREST), (1536, 360))
    draw.rectangle((1536, 1000, 2500, 1120), fill=(16, 28, 48))
    for x in range(1600, 2400, 48):
        draw.rectangle((x, 1030, x + 18, 1060), fill=(126, 182, 217) if (x // 48) % 3 else (230, 195, 106))


def spock(draw) -> None:
    paint_spock(draw._image)


def tardis(draw) -> None:
    draw.rectangle((1800, 220, 2140, 280), fill=(232, 168, 74))
    draw.rectangle((1760, 280, 2180, 1100), fill=(61, 111, 191))
    for top in (360, 560, 760):
        draw.rectangle((1820, top, 1960, top + 120), fill=(244, 247, 251))
        draw.rectangle((1980, top, 2120, top + 120), fill=(244, 247, 251))


def rebel(draw) -> None:
    draw.ellipse((1900, 180, 2400, 680), fill=(196, 180, 154))
    draw.polygon([(1800, 900), (2100, 760), (2360, 900), (2100, 1040)], fill=(224, 122, 61))


def dune(draw) -> None:
    draw.polygon([(1800, 1100), (2200, 760), (2559, 1100)], fill=(212, 160, 84))
    draw.rectangle((2140, 620, 2220, 900), fill=(140, 154, 123))
    draw.ellipse((2148, 540, 2212, 620), fill=(26, 18, 8))


def jungle(draw) -> None:
    draw.polygon([(1760, 1180), (1960, 360), (2160, 1180)], fill=(30, 74, 50))
    draw.polygon([(2080, 1200), (2280, 280), (2480, 1200)], fill=(20, 64, 42))
    draw.rectangle((2240, 760, 2320, 1200), fill=(90, 58, 32))
    draw.ellipse((2360, 520, 2396, 556), fill=(230, 177, 90))
    draw.ellipse((2140, 640, 2168, 668), fill=(246, 226, 122))


def monolith(draw) -> None:
    draw.rectangle((1600, 0, 2559, 1439), fill=(232, 232, 232))
    draw.rectangle((1900, 180, 2140, 1200), fill=(10, 10, 10))
    draw.ellipse((1988, 620, 2052, 684), fill=(255, 77, 77))


def main() -> None:
    chosen = set(sys.argv[1:]) or {"spock", "tardis", "rebel", "dune", "monolith", "jungle"}
    if "spock" in chosen:
        image = Image.new("RGB", (2560, 1440), (11, 16, 32))
        paint_spock(image)
        path = ROOT / "spock" / "assets" / "wallpaper.jpg"
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, "JPEG", quality=90)
    if "tardis" in chosen:
        save("tardis", (7, 16, 24), tardis)
    if "rebel" in chosen:
        save("rebel", (16, 14, 12), rebel)
    if "dune" in chosen:
        save("dune", (26, 18, 8), dune)
    if "monolith" in chosen:
        save("monolith", (10, 10, 10), monolith)
    if "jungle" in chosen:
        save("jungle", (12, 20, 16), jungle)


if __name__ == "__main__":
    main()
