#!/usr/bin/env python3
"""Grade a real photograph into a 2560×1440 terminal wallpaper.

The photo stays a photo. A dark tint, a vignette, and at most a few crisp
pixel accents are applied. The mascot is not painted into the image.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

WIDTH, HEIGHT = 2560, 1440


def _hex(value: str) -> tuple[int, int, int]:
    raw = value.lstrip("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))


def _cover(image: Image.Image) -> Image.Image:
    image = image.convert("RGB")
    scale = max(WIDTH / image.width, HEIGHT / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - WIDTH) // 2)
    top = max(0, (resized.height - HEIGHT) // 5)
    return resized.crop((left, top, left + WIDTH, top + HEIGHT))


def _tint(image: Image.Image, tint: tuple[int, int, int], amount: float) -> Image.Image:
    veil = Image.new("RGB", image.size, tint)
    return Image.blend(image, veil, amount)


def _vignette(image: Image.Image) -> Image.Image:
    """Darken toward the edges, and darkest at the bottom-left prompt."""
    pixels = image.load()
    for y in range(image.height):
        y_term = y / (image.height - 1)
        for x in range(image.width):
            x_term = x / (image.width - 1)
            edge = ((x_term - 0.62) ** 2 + (y_term - 0.28) ** 2) ** 0.5
            corner = (1 - x_term) * y_term
            shade = 1 - min(0.62, edge * 0.28 + corner * 0.55)
            red, green, blue = pixels[x, y]
            pixels[x, y] = (int(red * shade), int(green * shade), int(blue * shade))
    return image


def _grade_toward(image: Image.Image, tint: tuple[int, int, int], amount: float) -> Image.Image:
    """Pull the photo's color toward the theme tint. Luminance stays put."""
    if amount <= 0:
        return image
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue = pixels[x, y]
            luma = 0.30 * red + 0.50 * green + 0.20 * blue
            scale = luma / (0.30 * tint[0] + 0.50 * tint[1] + 0.20 * tint[2])
            target = tuple(min(255, int(channel * scale)) for channel in tint)
            pixels[x, y] = tuple(int(channel * (1 - amount) + aim * amount) for channel, aim in zip((red, green, blue), target))
    return image


def _accents(image: Image.Image, color: tuple[int, int, int], count: int) -> Image.Image:
    """A few crisp pixels. Not a pixel filter, and not a mascot."""
    if count <= 0:
        return image
    pixels = image.load()
    for index in range(count):
        x = 1700 + (index * 137) % 700
        y = 80 + (index * 89) % 280
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1)):
            pixels[x + dx, y + dy] = color
    return image


def grade(source: Path, output: Path, tint: str, strength: float, accent: str, accents: int, quality: int, grade_amount: float) -> None:
    image = _cover(Image.open(source))
    image = ImageEnhance.Color(image).enhance(0.85)
    image = _grade_toward(image, _hex(tint), grade_amount)
    image = _tint(image, _hex(tint), strength)
    image = ImageEnhance.Brightness(image).enhance(1.05)
    image = _vignette(image)
    image = image.filter(ImageFilter.SMOOTH)
    image = _accents(image, _hex(accent), accents)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, "JPEG", quality=quality, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Grade a photo into a theme wallpaper.")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tint", default="#0B1020")
    parser.add_argument("--strength", type=float, default=0.42)
    parser.add_argument("--accent", default="#7EB6D9")
    parser.add_argument("--accents", type=int, default=4)
    parser.add_argument("--quality", type=int, default=80)
    parser.add_argument("--grade", type=float, default=0.0)
    args = parser.parse_args()
    grade(args.source, args.output, args.tint, args.strength, args.accent, args.accents, args.quality, args.grade)


if __name__ == "__main__":
    main()
