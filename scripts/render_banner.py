#!/usr/bin/env python3
"""README banner.

Layout follows the wide night banner with a wordmark on the left and a row of
staggered theme cards on the right. The title is an original chunky pixel face
in three orange bands, with a thin offset outline. docs/banner.png is 2560×640
and docs/banner-1280.png is the same picture at half size.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from drone_scene import quadcopter
from dune_scene import worm
from rebel_scene import fighter
from spock_scene import enterprise
from themes_cli.color import contrast
from wave_scene import wave

ROOT = Path(__file__).resolve().parents[1]
W, H = 2560, 640

# Original block letters. Not Hermes' glyphs.
FONT = {
    "C": (
        ".#####.",
        "##...##",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##...##",
        ".#####.",
    ),
    "L": (
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "#######",
        "#######",
    ),
    "A": (
        "..###..",
        ".##.##.",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ),
    "U": (
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        ".#####.",
        "..###..",
    ),
    "D": (
        "#####..",
        "##..##.",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##..##.",
        "#####..",
    ),
    "E": (
        "#######",
        "#######",
        "##.....",
        "##.....",
        "######.",
        "######.",
        "##.....",
        "##.....",
        "#######",
        "#######",
    ),
    "T": (
        "#######",
        "#######",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
    ),
    "H": (
        "##...##",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ),
    "M": (
        "##...##",
        "###.###",
        "##.#.##",
        "##.#.##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ),
    "S": (
        ".#####.",
        "##...##",
        "##.....",
        ".####..",
        "...###.",
        ".....##",
        ".....##",
        "##...##",
        ".#####.",
        ".......",
    ),
    "-": (
        ".......",
        ".......",
        ".......",
        ".......",
        ".#####.",
        ".#####.",
        ".......",
        ".......",
        ".......",
        ".......",
    ),
}

BRIGHT = (255, 186, 74)
MID = (240, 122, 42)
DEEP = (208, 96, 36)
ECHO = ((232, 126, 58), (154, 72, 28), (92, 42, 18))
SUBTITLE = (236, 232, 224)
FEATURE = (214, 206, 196)


def _lerp(a, b, t: float):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _smooth(amount: float) -> float:
    amount = max(0.0, min(1.0, amount))
    return amount * amount * (3 - 2 * amount)


def _glyph(rows: tuple[str, ...], scale: int) -> Image.Image:
    height, width = len(rows), len(rows[0])
    mask = Image.new("L", (width * scale, height * scale), 0)
    pixels = mask.load()
    for y, row in enumerate(rows):
        for x, bit in enumerate(row):
            if bit != "#":
                continue
            for dy in range(scale):
                for dx in range(scale):
                    pixels[x * scale + dx, y * scale + dy] = 255
    return mask


def _edge(mask: Image.Image) -> Image.Image:
    width, height = mask.size
    src = mask.load()
    out = Image.new("L", mask.size, 0)
    dst = out.load()
    for y in range(height):
        for x in range(width):
            if not src[x, y]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or ny < 0 or nx >= width or ny >= height or not src[nx, ny]:
                    dst[x, y] = 255
                    break
    return out


def _banded(mask: Image.Image) -> Image.Image:
    width, height = mask.size
    src = mask.load()
    image = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    pixels = image.load()
    for y in range(height):
        color = BRIGHT if y < height * 0.34 else MID if y < height * 0.67 else DEEP
        for x in range(width):
            if src[x, y]:
                pixels[x, y] = (*color, 255)
    return image


def _title(scale: int) -> Image.Image:
    gap = 2 * scale
    masks = [_glyph(FONT[char], scale) for char in "CLAUDE-THEMES"]
    width = sum(mask.width for mask in masks) + gap * (len(masks) - 1)
    height = masks[0].height
    image = Image.new("RGBA", (width + 20, height + 16), (0, 0, 0, 0))
    x = 0
    for mask in masks:
        edge = _edge(mask)
        for shift, color in zip((4, 8, 12), ECHO):
            plate = Image.new("RGBA", mask.size, (0, 0, 0, 0))
            plate.paste(Image.new("RGBA", mask.size, (*color, 255)), mask=edge)
            image.alpha_composite(plate, (x + shift, shift))
        image.alpha_composite(_banded(mask), (x, 0))
        x += mask.width + gap
    return image


def _background() -> Image.Image:
    image = Image.new("RGB", (W, H))
    pixels = image.load()
    cx, cy = W * 0.58, H * 0.42
    for y in range(H):
        for x in range(W):
            dx = (x - cx) / (W * 0.72)
            dy = (y - cy) / (H * 0.85)
            vignette = min(1.0, (dx * dx + dy * dy) ** 0.5)
            color = _lerp((8, 10, 22), (28, 16, 48), vignette ** 1.4)
            # Ease the darker wordmark field into the card field. A hard edge reads as a seam.
            dark = _lerp(color, (5, 4, 10), 0.72)
            blend = _smooth((x - 1100) / 520)
            pixels[x, y] = _lerp(dark, color, blend)
    # Faint stars, kept off the wordmark so they cannot lighten the text.
    seed = 41
    for _ in range(220):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = seed % W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = seed % H
        if x < 1450 and y < 520:
            continue
        pixels[x, y] = (150, 160, 190) if seed % 5 == 0 else (70, 78, 110)
    return image


def _icon(size: int) -> Image.Image:
    tile = Image.new("RGB", (size, size))
    pixels = tile.load()
    for y in range(size):
        for x in range(size):
            pixels[x, y] = _lerp((255, 156, 64), (196, 52, 36), (x + y) / (2 * size))
    # A pixel asterisk, drawn on a coarse grid so it stays a mark, not a glyph we copied.
    mark = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cell = 4
    grid = 15
    origin = (size - grid * cell) // 2
    ink = (255, 246, 236, 255)
    dots = set()
    for radius in range(1, 7):
        dots.add((7, 7 - radius))
        dots.add((7, 7 + radius))
        dots.add((7 - radius, 7))
        dots.add((7 + radius, 7))
    for radius in range(1, 5):
        dots.add((7 - radius, 7 - radius))
        dots.add((7 + radius, 7 - radius))
        dots.add((7 - radius, 7 + radius))
        dots.add((7 + radius, 7 + radius))
    dots.add((7, 7))
    mp = mark.load()
    for gx, gy in dots:
        for dy in range(cell):
            for dx in range(cell):
                mp[origin + gx * cell + dx, origin + gy * cell + dy] = ink
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=28, fill=255)
    tile = tile.convert("RGBA")
    tile.alpha_composite(mark)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(tile, mask=mask)
    return out


def _mascot(frame: list[str], palette: dict[str, str], scale: int) -> Image.Image:
    height, width = len(frame), len(frame[0])
    image = Image.new("RGBA", (width * scale, height * scale), (0, 0, 0, 0))
    pixels = image.load()
    for y, row in enumerate(frame):
        for x, letter in enumerate(row):
            if letter == ".":
                continue
            raw = palette[letter].lstrip("#")
            color = tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))
            for dy in range(scale):
                for dx in range(scale):
                    pixels[x * scale + dx, y * scale + dy] = (*color, 255)
    return image


def _card(wallpaper: Image.Image, crop: tuple[int, int, int, int], mascot: Image.Image, accent: str, gain: float) -> Image.Image:
    card_w, card_h = 224, 520
    photo = wallpaper.crop(crop).resize((card_w, card_h), Image.Resampling.LANCZOS)
    photo = ImageEnhance.Brightness(photo).enhance(gain)
    photo = ImageEnhance.Color(photo).enhance(0.92)
    photo = photo.convert("RGBA")
    shade = Image.new("RGBA", photo.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(shade)
    for y in range(card_h):
        fade = _smooth((y - card_h * 0.48) / (card_h * 0.52))
        alpha = int(215 * fade)
        draw.line([(0, y), (card_w, y)], fill=(8, 10, 16, alpha))
    photo.alpha_composite(shade)
    card = photo
    mx = (card_w - mascot.width) // 2
    my = max(8, card_h - 32 - mascot.height)
    card.alpha_composite(mascot, (mx, my))
    red, green, blue = (int(accent[i : i + 2], 16) for i in (1, 3, 5))
    base = ImageDraw.Draw(card)
    base.rectangle((16, card_h - 14, card_w - 16, card_h - 8), fill=(red, green, blue, 255))
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=26, fill=255)
    out = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    out.paste(card, mask=mask)
    return out


def _worst(image: Image.Image, box: tuple[int, int, int, int], color: str) -> float:
    pixels = image.load()
    x0, y0, x1, y1 = box
    worst = 99.0
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            red, green, blue = pixels[x, y][:3]
            worst = min(worst, contrast(color, f"#{red:02X}{green:02X}{blue:02X}"))
    return worst


def _showcase() -> None:
    """Five window previews, three over two, on the same night field as the banner."""
    names = (
        ("Spock", "docs/previews/spock-window.png", "#7EB6D9"),
        ("Great Wave", "docs/previews/great-wave-window.png", "#7EB4D6"),
        ("Rebel", "docs/previews/rebel-window.png", "#E07A3D"),
        ("Dune", "docs/previews/dune-window.png", "#D4A054"),
        ("Drone", "docs/previews/drone-window.png", "#5ED0D8"),
    )
    cell_w, cell_h = 520, 292
    gap_x, gap_y = 28, 36
    margin = 40
    caption_h = 44
    width = margin * 2 + cell_w * 3 + gap_x * 2
    height = margin * 2 + (cell_h + caption_h) * 2 + gap_y
    canvas = Image.new("RGB", (width, height))
    pixels = canvas.load()
    for y in range(height):
        for x in range(width):
            dx = (x - width / 2) / (width * 0.7)
            dy = (y - height / 2) / (height * 0.85)
            vignette = min(1.0, (dx * dx + dy * dy) ** 0.5)
            pixels[x, y] = _lerp((8, 10, 22), (28, 16, 48), vignette ** 1.35)
    font = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Regular.ttf", 26)
    positions = []
    for index in range(3):
        positions.append((margin + index * (cell_w + gap_x), margin))
    row2 = margin + (width - margin * 2 - (cell_w * 2 + gap_x)) // 2
    top2 = margin + cell_h + caption_h + gap_y
    positions.append((row2, top2))
    positions.append((row2 + cell_w + gap_x, top2))
    for (name, path, accent), (x, y) in zip(names, positions):
        window = Image.open(ROOT / path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        mask = Image.new("L", (cell_w, cell_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, cell_w - 1, cell_h - 1), radius=18, fill=255)
        canvas.paste(window, (x, y), mask)
        draw = ImageDraw.Draw(canvas)
        red, green, blue = (int(accent[i : i + 2], 16) for i in (1, 3, 5))
        draw.rectangle((x, y + cell_h + 10, x + 36, y + cell_h + 14), fill=(red, green, blue))
        draw.text((x + 46, y + cell_h + 4), name, font=font, fill=(236, 232, 224))
    out = ROOT / "docs" / "showcase.png"
    canvas.save(out, quality=92)
    print(f"showcase {canvas.size[0]}x{canvas.size[1]} {out.stat().st_size} bytes")


def render() -> None:
    image = _background().convert("RGBA")
    icon = _icon(120)
    title = _title(8)
    icon_y = 168
    image.alpha_composite(icon, (88, icon_y))
    title_x, title_y = 232, 178
    # Measure the title against the background before the letters cover it.
    title_box = (title_x, title_y, title_x + title.width, title_y + title.height)
    deep = f"#{DEEP[0]:02X}{DEEP[1]:02X}{DEEP[2]:02X}"
    bright = f"#{BRIGHT[0]:02X}{BRIGHT[1]:02X}{BRIGHT[2]:02X}"
    ratios = {
        "title-deep": _worst(image, title_box, deep),
        "title-bright": _worst(image, title_box, bright),
    }
    image.alpha_composite(title, (title_x, title_y))

    subtitle = "Immersive themes for Claude Code"
    feature = "5 themes  ·  pixel art  ·  real-photo wallpapers  ·  status lines"
    sub_font = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Regular.ttf", 34)
    feat_font = ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf", 22)
    draw = ImageDraw.Draw(image)
    sub_y = icon_y + 132
    feat_y = sub_y + 78
    sub_box = (title_x, sub_y, title_x + 760, sub_y + 44)
    feat_box = (title_x, feat_y, title_x + 980, feat_y + 32)
    ratios["subtitle"] = _worst(image, sub_box, "#ECE8E0")
    ratios["feature"] = _worst(image, feat_box, "#D6CEC4")
    for name, ratio in ratios.items():
        if ratio < 4.5:
            raise SystemExit(f"{name} contrast {ratio:.2f}")
    draw.text((title_x, sub_y), subtitle, font=sub_font, fill=SUBTITLE)
    underline = Image.new("RGBA", (210, 5), (0, 0, 0, 0))
    up = underline.load()
    for x in range(210):
        up[x, 0] = up[x, 1] = up[x, 2] = up[x, 3] = up[x, 4] = (*_lerp((224, 112, 48), (124, 78, 210), x / 209), 255)
    image.alpha_composite(underline, (title_x, sub_y + 50))
    draw.text((title_x, feat_y), feature, font=feat_font, fill=FEATURE)

    ship_p, ship_f, _ = enterprise()
    wave_p, wave_f, _ = wave()
    wing_p, wing_f, _ = fighter()
    worm_p, worm_f, _ = worm()
    quad_p, quad_f, _ = quadcopter()
    wallpapers = {
        "spock": Image.open(ROOT / "pack/spock/assets/wallpaper.jpg").convert("RGB"),
        "great-wave": Image.open(ROOT / "pack/great-wave/assets/wallpaper.jpg").convert("RGB"),
        "rebel": Image.open(ROOT / "pack/rebel/assets/wallpaper.jpg").convert("RGB"),
        "dune": Image.open(ROOT / "pack/dune/assets/wallpaper.jpg").convert("RGB"),
        "drone": Image.open(ROOT / "pack/drone/assets/wallpaper.jpg").convert("RGB"),
    }
    cards = (
        ("spock", (1680, 200, 2280, 1240), _mascot(ship_f[1], ship_p, 4), "#7EB6D9", 96, 0.62),
        ("great-wave", (400, 180, 1400, 1380), _mascot(wave_f[1], wave_p, 4), "#7EB4D6", 36, 2.7),
        ("rebel", (1560, 160, 2160, 1200), _mascot(wing_f[1], wing_p, 3), "#E07A3D", 64, 0.62),
        ("dune", (1400, 60, 2200, 1260), _mascot(worm_f[1], worm_p, 3), "#D4A054", 24, 1.75),
        ("drone", (1680, 160, 2280, 1200), _mascot(quad_f[1], quad_p, 3), "#5ED0D8", 88, 0.62),
    )
    card_w, gap = 224, 22
    x = W - 48 - (card_w * 5 + gap * 4)
    for theme_id, crop, mascot, accent, top, gain in cards:
        image.alpha_composite(_card(wallpapers[theme_id], crop, mascot, accent, gain), (x, top))
        x += card_w + gap

    flat = image.convert("RGB")
    docs = ROOT / "docs"
    flat.save(docs / "banner.png", quality=92)
    flat.resize((1280, 320), Image.Resampling.NEAREST).save(docs / "banner-1280.png", quality=92)
    print("contrast " + " ".join(f"{name} {ratio:.2f}" for name, ratio in ratios.items()))
    print(f"banner {(docs / 'banner.png').stat().st_size} bytes")
    _showcase()


if __name__ == "__main__":
    render()
