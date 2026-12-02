#!/usr/bin/env python3
"""Grade a real photograph into a 2560×1440 terminal wallpaper.

The photo stays a photo. A dark tint, a vignette, and at most a few crisp
pixel accents are applied. The mascot is not painted into the image.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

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
    """Keep the print readable. Indigo stays Prussian blue and the foam stays cream."""
    pixels = image.load()
    tr, tg, tb = tint
    paper_hue = (tr * 0.2 + 42, tg * 0.2 + 40, tb * 0.15 + 36)
    prussian = (16.0, 58.0, 132.0)
    foam_cap = (214.0, 198.0, 162.0)
    prussian_luma = 0.2126 * prussian[0] + 0.7152 * prussian[1] + 0.0722 * prussian[2]
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue = [float(channel) for channel in pixels[x, y]]
            luma = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255
            chroma = (max(red, green, blue) - min(red, green, blue)) / 255
            blue_lead = max(0.0, blue - max(red, green)) / 255
            gain = 0.55 + 0.22 * (1 - luma)
            mixed_r = red * gain
            mixed_g = green * gain
            mixed_b = blue * gain
            paper = (1 - _smooth(0.04, 0.16, chroma)) * (1 - _smooth(0.02, 0.10, blue_lead))
            shift = paper * 0.45
            mixed_r = mixed_r * (1 - shift) + paper_hue[0] * shift
            mixed_g = mixed_g * (1 - shift) + paper_hue[1] * shift
            mixed_b = mixed_b * (1 - shift) + paper_hue[2] * shift
            tide = _smooth(0.015, 0.08, max(blue_lead, chroma * 0.35)) * (1 - paper)
            tone = 0.2126 * mixed_r + 0.7152 * mixed_g + 0.0722 * mixed_b
            scale = max(0.35, min(1.35, tone / prussian_luma))
            mixed_r = mixed_r * (1 - tide) + prussian[0] * scale * tide
            mixed_g = mixed_g * (1 - tide) + prussian[1] * scale * tide
            mixed_b = mixed_b * (1 - tide) + prussian[2] * scale * tide
            foam = _smooth(0.52, 0.78, luma) * (1 - _smooth(0.03, 0.12, blue_lead)) * (1 - tide * 0.85)
            pixels[x, y] = (
                int(max(0.0, min(255.0, mixed_r * (1 - foam) + foam_cap[0] * foam))),
                int(max(0.0, min(255.0, mixed_g * (1 - foam) + foam_cap[1] * foam))),
                int(max(0.0, min(255.0, mixed_b * (1 - foam) + foam_cap[2] * foam))),
            )
    return image


def _lift_wave_detail(image: Image.Image) -> Image.Image:
    """Sharpen the crest. The right of the frame, where the scrim lifts, gets the most."""
    soft = image.filter(ImageFilter.GaussianBlur(radius=1.3))
    source = image.load()
    blurred = soft.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            amount = 0.35 + 0.85 * _smooth(0.42, 0.72, x / (width - 1))
            red, green, blue = source[x, y]
            br, bg, bb = blurred[x, y]
            source[x, y] = (
                int(max(0, min(255, red + (red - br) * amount))),
                int(max(0, min(255, green + (green - bg) * amount))),
                int(max(0, min(255, blue + (blue - bb) * amount))),
            )
    return image


def _smooth_paper(image: Image.Image) -> Image.Image:
    """Blur the paper and the specks. Long woodblock lines and foam claws stay put."""
    blur = image.filter(ImageFilter.GaussianBlur(radius=6))
    gray = image.convert("L")
    tone = gray.load()
    pixels = image.load()
    soft = blur.load()
    width, height = image.size
    for y in range(height):
        y0 = max(0, y - 7)
        y1 = min(height - 1, y + 7)
        for x in range(width):
            x0 = max(0, x - 7)
            x1 = min(width - 1, x + 7)
            horizontal = abs(int(tone[x0, y]) - int(tone[x1, y]))
            vertical = abs(int(tone[x, y0]) - int(tone[x, y1]))
            # A claw or a cut line is long in one direction. A speck changes both.
            if max(horizontal, vertical) > 26 and min(horizontal, vertical) < 16:
                continue
            pixels[x, y] = soft[x, y]
    return image


def _remove_specks(image: Image.Image) -> Image.Image:
    """Drop isolated paper specks. A long line keeps a high difference along its length."""
    import numpy as np

    median_image = image.filter(ImageFilter.MedianFilter(size=9))
    source = np.asarray(image).astype(np.int16)
    median = np.asarray(median_image).astype(np.int16)
    gray = source.mean(axis=2)
    difference = np.abs(gray - median.mean(axis=2))
    window = 15
    pad = window // 2

    def rolling_mean(values: np.ndarray, axis: int) -> np.ndarray:
        if axis == 1:
            padded = np.pad(values, ((0, 0), (pad, pad)), mode="edge")
            cumulative = np.cumsum(padded, axis=1)
            cumulative = np.concatenate([np.zeros((values.shape[0], 1)), cumulative], axis=1)
            total = cumulative[:, window : window + values.shape[1]] - cumulative[:, : values.shape[1]]
        else:
            padded = np.pad(values, ((pad, pad), (0, 0)), mode="edge")
            cumulative = np.cumsum(padded, axis=0)
            cumulative = np.concatenate([np.zeros((1, values.shape[1])), cumulative], axis=0)
            total = cumulative[window : window + values.shape[0], :] - cumulative[: values.shape[0], :]
        return total / window

    along = np.maximum(rolling_mean(difference, 1), rolling_mean(difference, 0))
    speck = (difference > 11) & (along < 16)
    source[speck] = median[speck]
    return Image.fromarray(source.astype(np.uint8), "RGB")


def _text_scrims(image: Image.Image, reach: float = 0.66, plateau: tuple[float, float, float] | None = None) -> Image.Image:
    """Feather a left scrim and a footer scrim. No flat band and no hard edge.

    The densest point of the left scrim keeps a little of the print, so the
    water still reads through it. `reach` is how far a gaussian scrim spreads.
    `plateau` is (hold, end, peak): full strength until `hold`, then gone by `end`.
    """
    pixels = image.load()
    width, height = image.size
    dark = (5, 8, 14)
    for y in range(height):
        y_term = y / (height - 1)
        if plateau is None:
            bottom = _smooth(0.58, 1.0, y_term) * 0.70
        else:
            bottom = _smooth(0.72, 0.90, y_term) * 0.92
        for x in range(width):
            x_term = x / (width - 1)
            if plateau is None:
                # Gaussian falloff from the left edge. Peak mix is 0.80, so 20% of the print remains.
                left = 0.80 * (2.718281828 ** -((x_term / reach) ** 2))
            else:
                hold, end, peak = plateau
                left = peak * (1 - _smooth(hold, end, x_term))
            shade = 1 - (1 - left) * (1 - bottom)
            red, green, blue = pixels[x, y]
            pixels[x, y] = (
                int(red * (1 - shade) + dark[0] * shade),
                int(green * (1 - shade) + dark[1] * shade),
                int(blue * (1 - shade) + dark[2] * shade),
            )
    return image


def place_print(source: Path, output: Path, tint: str, quality: int) -> None:
    """Full-bleed the print in its original orientation, past the cartouche."""
    src = Image.open(source).convert("RGB")
    # The Met scan's cartouche sits in the upper left. Start the crop to its right
    # so the curl fills the frame and Fuji stays inside a 16:9 full-bleed.
    left = 420
    top = 90
    crop_w = src.width - left
    crop_h = int(round(crop_w * 9 / 16))
    if top + crop_h > src.height:
        crop_h = src.height - top
        crop_w = int(round(crop_h * 16 / 9))
    image = src.crop((left, top, left + crop_w, top + crop_h))
    image = image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    image = _grade_wave_photo(image, _hex(tint))
    image = _lift_wave_detail(image)
    image = _remove_specks(image)
    # The scrim covers the text column and is gone across the right 45%.
    # Full strength through the text column, then a long feather so the right of the print has no edge.
    image = _text_scrims(image, plateau=(0.44, 0.78, 0.87))
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, "JPEG", quality=quality, optimize=True)


def _hud_brackets(image: Image.Image) -> Image.Image:
    """A faint cyan reticle in the open upper-right, clear of the text column."""
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    pen = ImageDraw.Draw(overlay)
    color = (94, 208, 216, 78)
    arm = 64
    marks = ((1680, 150, 1, 1), (2320, 150, -1, 1), (2320, 520, -1, -1))
    for x, y, sx, sy in marks:
        pen.line([(x, y), (x + sx * arm, y)], fill=color, width=3)
        pen.line([(x, y), (x, y + sy * arm)], fill=color, width=3)
    cx, cy = 2060, 340
    pen.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), outline=color, width=2)
    for start, end in (((cx - 40, cy), (cx - 22, cy)), ((cx + 22, cy), (cx + 40, cy)), ((cx, cy - 40), (cx, cy - 22)), ((cx, cy + 22), (cx, cy + 40))):
        pen.line([start, end], fill=color, width=2)
    return Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")


def place_scene(source: Path, output: Path, tint: str, quality: int, mode: str) -> None:
    """Full-bleed a public-domain photograph and lay the same feathered scrims on it."""
    src = Image.open(source).convert("RGB")
    if mode == "moon":
        scale = 1180 / src.height
        resized = src.resize((round(src.width * scale), round(src.height * scale)), Image.Resampling.LANCZOS)
        image = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        image.paste(resized, (int(1980 - resized.width / 2), int(820 - resized.height / 2)))
        image = ImageEnhance.Brightness(image).enhance(0.62)
        image = _grade_toward(image, _hex(tint), 0.18)
    elif mode == "dunes":
        width, height = src.size
        src = src.crop((int(width * 0.12), int(height * 0.04), int(width * 0.98), int(height * 0.70)))
        image = _cover(src)
        image = ImageEnhance.Color(image).enhance(0.5)
        image = ImageEnhance.Brightness(image).enhance(0.38)
        image = _grade_toward(image, _hex(tint), 0.35)
    elif mode == "terrain":
        image = _cover(src)
        image = ImageEnhance.Color(image).enhance(0.72)
        image = ImageEnhance.Brightness(image).enhance(0.46)
        image = _grade_toward(image, _hex(tint), 0.28)
        image = _hud_brackets(image)
    elif mode == "aerial":
        width, height = src.size
        src = src.crop((int(width * 0.18), 0, int(width * 0.83), height))
        image = _cover(src)
        image = ImageEnhance.Color(image).enhance(0.4)
        image = ImageEnhance.Brightness(image).enhance(0.34)
        image = _grade_toward(image, _hex(tint), 0.5)
    else:
        raise SystemExit(f"unknown scene {mode}")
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
    parser.add_argument("--layout", choices=("cover", "orb", "print", "moon", "dunes", "aerial", "terrain"), default="cover")
    parser.add_argument("--center", default="1760,980")
    parser.add_argument("--scale", type=float, default=1.65)
    args = parser.parse_args()
    if args.layout == "print":
        place_print(args.source, args.output, args.tint, args.quality)
        return
    if args.layout in {"moon", "dunes", "aerial", "terrain"}:
        place_scene(args.source, args.output, args.tint, args.quality, args.layout)
        return
    if args.layout == "orb":
        cx, cy = (int(part) for part in args.center.split(","))
        place_orb(args.source, args.output, (cx, cy), args.scale, args.tint, args.accent, args.accents, args.quality)
        return
    grade(args.source, args.output, args.tint, args.strength, args.accent, args.accents, args.quality, args.grade)


if __name__ == "__main__":
    main()
