#!/usr/bin/env python3
"""Grade a real photograph into a 2560×1440 terminal wallpaper.

The photo stays a photo. A dark tint, a vignette, and at most a few crisp
pixel accents are applied. The mascot is not painted into the image.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageFilter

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


def _stars(image: Image.Image, color: tuple[int, int, int], count: int) -> Image.Image:
    """A few crisp stars in the dark sky. They are not a pixel filter."""
    if count <= 0:
        return image
    pixels = image.load()
    for index in range(count):
        x = 80 + (index * 173) % 820
        y = 60 + (index * 97) % 420
        red, green, blue = pixels[x, y]
        if red + green + blue > 70:
            continue
        pixels[x, y] = color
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


def _cool_darks(image: Image.Image, tint: tuple[int, int, int], amount: float) -> Image.Image:
    """Shift only the black sky toward the theme tint. The planet stays its own color."""
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue = pixels[x, y]
            if red + green + blue > 90:
                continue
            pixels[x, y] = tuple(int(channel * (1 - amount) + aim * amount) for channel, aim in zip((red, green, blue), tint))
    return image


def _push_shadows(image: Image.Image, tint: tuple[int, int, int], amount: float) -> Image.Image:
    """Tint only the shadows. Highlights stay the photograph's own color."""
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue = pixels[x, y]
            luma = (0.30 * red + 0.50 * green + 0.20 * blue) / 255
            if luma > 0.22:
                continue
            mix = amount * (1 - luma / 0.22)
            pixels[x, y] = tuple(int(channel * (1 - mix) + aim * mix) for channel, aim in zip((red, green, blue), tint))
    return image


def _rim_glow(image: Image.Image, planet: Image.Image) -> Image.Image:
    """A soft light in the sky along the limb, not on the ice or the clouds."""
    mask = planet.convert("L").point(lambda value: 255 if value > 12 else 0)
    dilated = mask.filter(ImageFilter.MaxFilter(9))
    rim = ImageChops.subtract(dilated, mask).filter(ImageFilter.GaussianBlur(5))
    glow = Image.new("RGB", image.size, (120, 146, 176))
    lit = Image.blend(image, glow, 0.40)
    return Image.composite(lit, image, rim)


def place_orb(source: Path, output: Path, center: tuple[int, int], scale: float, tint: str, accent: str, accents: int, quality: int) -> None:
    """Put a planet-on-black photograph on the canvas, limb toward the lower right."""
    photo = Image.open(source).convert("RGB")
    resized = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    left = int(center[0] - resized.width / 2)
    top = int(center[1] - resized.height / 2)
    canvas.paste(resized, (left, top))
    planet = canvas.copy()
    canvas = ImageEnhance.Color(canvas).enhance(0.82)
    canvas = ImageEnhance.Brightness(canvas).enhance(0.58)
    canvas = _push_shadows(canvas, _hex(tint), 0.55)
    canvas = _vignette(canvas)
    canvas = _rim_glow(canvas, planet)
    canvas = canvas.filter(ImageFilter.SMOOTH)
    canvas = _stars(canvas, _hex(accent), accents)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, "JPEG", quality=quality, optimize=True)


def _smooth(edge0: float, edge1: float, value: float) -> float:
    if edge1 == edge0:
        return 0.0
    span = max(0.0, min(1.0, (value - edge0) / (edge1 - edge0)))
    return span * span * (3 - 2 * span)


def _grade_wave_photo(image: Image.Image, tint: tuple[int, int, int]) -> Image.Image:
    """Pull the print down to a low key. Paper goes grey-navy, foam stays a muted cream."""
    pixels = image.load()
    tr, tg, tb = tint
    paper_hue = (tr * 0.25 + 36, tg * 0.3 + 40, tb * 0.2 + 52)
    foam_cap = (118.0, 110.0, 96.0)
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue = [float(channel) for channel in pixels[x, y]]
            luma = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255
            warmth = (red - blue) / 255
            paper = _smooth(0.03, 0.14, warmth) * _smooth(0.4, 0.75, luma)
            foam = _smooth(0.72, 0.92, luma) * (1 - _smooth(0.05, 0.16, warmth))
            gain = 0.16 + 0.34 * (1 - luma)
            darkened_r = red * gain
            darkened_g = green * gain
            darkened_b = blue * gain
            shift = paper * 0.8 * (1 - foam * 0.35)
            mixed_r = darkened_r * (1 - shift) + paper_hue[0] * shift
            mixed_g = darkened_g * (1 - shift) + paper_hue[1] * shift
            mixed_b = darkened_b * (1 - shift) + paper_hue[2] * shift
            pixels[x, y] = (
                int(max(0.0, min(255.0, mixed_r * (1 - foam) + foam_cap[0] * foam))),
                int(max(0.0, min(255.0, mixed_g * (1 - foam) + foam_cap[1] * foam))),
                int(max(0.0, min(255.0, mixed_b * (1 - foam) + foam_cap[2] * foam))),
            )
    return image


def _text_scrims(image: Image.Image) -> Image.Image:
    """Darken the left text column and the footer. The print stays in its own orientation."""
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        y_term = y / (height - 1)
        bottom = _smooth(0.68, 0.92, y_term)
        for x in range(width):
            x_term = x / (width - 1)
            if x_term <= 0.46:
                left = 1.0
            else:
                left = 1 - _smooth(0.46, 0.60, x_term)
            shade = 1 - (1 - left * 0.86) * (1 - bottom * 0.74)
            red, green, blue = pixels[x, y]
            pixels[x, y] = (
                int(red * (1 - shade) + 5 * shade),
                int(green * (1 - shade) + 8 * shade),
                int(blue * (1 - shade) + 14 * shade),
            )
    return image


def place_print(source: Path, output: Path, tint: str, quality: int) -> None:
    """Full-bleed the print in its original orientation, with the curl kept large."""
    src = Image.open(source).convert("RGB")
    src = src.filter(ImageFilter.GaussianBlur(radius=0.6))
    scale = max(WIDTH / src.width, HEIGHT / src.height) * 1.12
    resized = src.resize((round(src.width * scale), round(src.height * scale)), Image.Resampling.LANCZOS)
    left = int((resized.width - WIDTH) * 0.18)
    overflow = resized.height - HEIGHT
    top = int(overflow * 0.34)
    image = resized.crop((left, top, left + WIDTH, top + HEIGHT))
    image = _grade_wave_photo(image, _hex(tint))
    image = image.filter(ImageFilter.MedianFilter(size=3))
    image = _vignette(image)
    image = _text_scrims(image)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, "JPEG", quality=quality, optimize=True)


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
    parser.add_argument("--layout", choices=("cover", "orb", "print"), default="cover")
    parser.add_argument("--center", default="1760,980")
    parser.add_argument("--scale", type=float, default=1.65)
    args = parser.parse_args()
    if args.layout == "print":
        place_print(args.source, args.output, args.tint, args.quality)
        return
    if args.layout == "orb":
        cx, cy = (int(part) for part in args.center.split(","))
        place_orb(args.source, args.output, (cx, cy), args.scale, args.tint, args.accent, args.accents, args.quality)
        return
    grade(args.source, args.output, args.tint, args.strength, args.accent, args.accents, args.quality, args.grade)


if __name__ == "__main__":
    main()
