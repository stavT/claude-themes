#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / "pack"


def save(theme_id: str, bg: tuple[int, int, int], draw_fn) -> None:
    image = Image.new("RGB", (2560, 1440), bg)
    draw_fn(ImageDraw.Draw(image))
    path = ROOT / theme_id / "assets" / "wallpaper.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "JPEG", quality=90)


def spock(draw) -> None:
    draw.rectangle((1760, 360, 2140, 980), fill=(30, 74, 110))
    draw.ellipse((1820, 280, 2100, 620), fill=(240, 210, 180))
    draw.pieslice((1820, 260, 2100, 520), 200, 340, fill=(44, 36, 22))
    draw.rectangle((1840, 600, 2080, 640), fill=(196, 165, 116))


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
    save("spock", (11, 16, 32), spock)
    save("tardis", (7, 16, 24), tardis)
    save("rebel", (16, 14, 12), rebel)
    save("dune", (26, 18, 8), dune)
    save("monolith", (10, 10, 10), monolith)
    save("jungle", (12, 20, 16), jungle)


if __name__ == "__main__":
    main()
