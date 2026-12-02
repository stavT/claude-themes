#!/usr/bin/env python3
"""Wide pixel panorama for the README header.

Five worlds in one scene, nearest-neighbor upscaled from 320×90. The GIF
blinks a cursor, twinkles stars, shimmers the wave, flickers the engines,
and spins the rotors. docs/hero.png is the first frame.
"""

import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from drone_scene import quadcopter
from dune_scene import worm
from rebel_scene import fighter
from spock_scene import enterprise
from wave_scene import wave

ROOT = Path(__file__).resolve().parents[1]
LOW_W, LOW_H = 320, 90
SCALE = 4
FRAMES = 8
BACKING = (7, 12, 20)
TITLE = (244, 240, 230)
SUBTITLE = (198, 210, 220)

BAYER = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)

TITLE_FONT = ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf", 15)
SUB_FONT = ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf", 13)


def _stars(frame: int):
    points = []
    seed = 17
    for n in range(28):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = 2 + seed % 120
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = 2 + seed % 48
        points.append((x, y, n))
    lit = []
    for x, y, n in points:
        if (n + frame) % 5 == 0:
            continue
        lit.append((x, y, (236, 242, 250) if n % 3 else (140, 168, 200)))
    return lit


def _lerp(a, b, amount: float):
    return tuple(int(a[channel] + (b[channel] - a[channel]) * amount) for channel in range(3))


def _smooth(amount: float) -> float:
    amount = max(0.0, min(1.0, amount))
    return amount * amount * (3 - 2 * amount)


def _background(x: int, y: int, frame: int):
    """Sky and ground slide from one world into the next. No hard column."""
    skies = ((6, 10, 22), (10, 28, 64), (8, 10, 18), (72, 48, 32), (78, 112, 136))
    grounds = ((6, 10, 22), (18, 48, 96), (18, 20, 16), (150, 96, 48), (42, 104, 52))
    # Walk the four handoffs. Each one eases across the whole width, so they overlap.
    position = x / (LOW_W - 1) * 4
    band = min(3, int(position))
    local = _smooth(position - band)
    sky = _lerp(skies[band], skies[band + 1], local)
    ground = _lerp(grounds[band], grounds[band + 1], local)
    horizon = 30 + int(3 * math.sin(x * 0.04))
    color = sky if y < horizon else ground
    # Dune ridges lighten and darken the ground where the desert is present.
    desert = _smooth(1 - abs(x - 214) / 80)
    if y >= horizon - 4 and desert > 0:
        crest = 14 * math.sin(y * 0.22)
        slope = math.cos((x - crest) * 0.09)
        lift = int(46 * slope * desert)
        grain = (BAYER[y % 4][x % 4] - 8) // 2
        color = tuple(max(0, min(255, channel + lift + grain)) for channel in color)
    # Crop rows fade in over the fields.
    crops = _smooth((x - 230) / 70)
    if y >= horizon and crops > 0 and (y - horizon) % 3 == 0:
        if (BAYER[y % 4][x % 4] + 0.5) / 16 < crops:
            color = tuple(max(0, channel - 28) for channel in color)
    # A cratered moon, lit on the left, sitting on the horizon.
    dx, dy = x - 162, y - (horizon - 8)
    if dx * dx + dy * dy < 20 * 20:
        lit = dx < 1
        moon = (186, 188, 194) if lit else (58, 60, 66)
        if (dx + 6) ** 2 + (dy - 2) ** 2 < 14:
            moon = (140, 142, 148) if lit else (36, 38, 44)
        if (dx - 7) ** 2 + (dy + 5) ** 2 < 8:
            moon = (160, 162, 168) if lit else (32, 34, 40)
        cover = _smooth(1 - abs(x - 162) / 78)
        if (BAYER[y % 4][x % 4] + 0.5) / 16 < cover:
            color = moon
    # Foam on the water, only while the wave is the ground.
    if  horizon - 2 <= y <= horizon + 1 and 70 < x < 150:
        if (BAYER[y % 4][x % 4] + 0.5) / 16 < _smooth(1 - abs(x - 110) / 50):
            color = (196, 184, 156)
    return color


def _blit(canvas, grid, palette, origin, scale: int) -> None:
    px = canvas.load()
    ox, oy = origin
    for y, row in enumerate(grid):
        for x, letter in enumerate(row):
            if letter == ".":
                continue
            raw = palette[letter].lstrip("#")
            color = tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))
            for dy in range(scale):
                for dx in range(scale):
                    px[ox + x * scale + dx, oy + y * scale + dy] = color


def _stamp(canvas: Image.Image, text: str, font: ImageFont.FreeTypeFont, origin, color) -> int:
    """Threshold a hinted monospace face onto the low-res grid so the upscale stays crisp."""
    bbox = font.getbbox(text)
    width, height = bbox[2] + 2, bbox[3] + 2
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).text((1, -bbox[1]), text, font=font, fill=255)
    mask = mask.point(lambda value: 255 if value >= 140 else 0)
    pixels = canvas.load()
    bits = mask.load()
    ox, oy = origin
    for y in range(height):
        for x in range(width):
            if bits[x, y] and 0 <= ox + x < LOW_W and 0 <= oy + y < LOW_H:
                pixels[ox + x, oy + y] = color
    return bbox[2]


def render() -> None:
    from themes_cli.color import contrast

    title_ratio = contrast("#F4F0E6", "#070C14")
    sub_ratio = contrast("#C6D2DC", "#070C14")
    if title_ratio < 4.5 or sub_ratio < 4.5:
        raise SystemExit(f"hero title contrast {title_ratio:.2f} / {sub_ratio:.2f}")
    ship_palette, ship_frames, _ = enterprise()
    wave_palette, wave_frames, _ = wave()
    wing_palette, wing_frames, _ = fighter()
    worm_palette, worm_frames, _ = worm()
    quad_palette, quad_frames, _ = quadcopter()
    stars = [_stars(frame) for frame in range(FRAMES)]
    low_frames = []
    title = "* claude-themes"
    subtitle = "immersive themes for Claude Code"
    for frame in range(FRAMES):
        image = Image.new("RGB", (LOW_W, LOW_H))
        px = image.load()
        for y in range(LOW_H):
            for x in range(LOW_W):
                px[x, y] = _background(x, y, frame)
        for x, y, color in stars[frame]:
            fade = x / 120
            if (BAYER[y % 4][x % 4] + 0.5) / 16 > fade:
                px[x, y] = color
        # Cyan brackets in the open corner of the fields, above the title strip.
        hud = (94, 208, 216)
        for x, y, sx, sy in ((286, 6, 1, 1), (310, 6, -1, 1), (310, 22, -1, -1)):
            for step in range(8):
                px[x + sx * step, y] = hud
                px[x, y + sy * step] = hud
        px[298, 14] = hud
        _blit(image, ship_frames[frame % 4], ship_palette, (4, 18), 2)
        _blit(image, wave_frames[frame % 4], wave_palette, (74, 12), 1)
        _blit(image, wing_frames[frame % 4], wing_palette, (132, 8), 1)
        _blit(image, worm_frames[frame % 4], worm_palette, (198, 8), 1)
        _blit(image, quad_frames[frame % 4], quad_palette, (276, 6), 2)
        for y in range(54, LOW_H):
            for x in range(LOW_W):
                px[x, y] = BACKING
        label = "* claude-themes"
        label_w = TITLE_FONT.getbbox(label)[2]
        cursor_gap = 8
        start = (LOW_W - (label_w + cursor_gap)) // 2
        _stamp(image, label, TITLE_FONT, (start, 57), TITLE)
        if frame < FRAMES // 2:
            for gy in range(10):
                for gx in range(6):
                    px[start + label_w + 2 + gx, 60 + gy] = TITLE
        sub_w = SUB_FONT.getbbox(subtitle)[2]
        _stamp(image, subtitle, SUB_FONT, ((LOW_W - sub_w) // 2, 74), SUBTITLE)
        low_frames.append(image.resize((LOW_W * SCALE, LOW_H * SCALE), Image.Resampling.NEAREST))
    out_dir = ROOT / "docs"
    low_frames[0].save(out_dir / "hero.png")
    raw = Path(tempfile.gettempdir()) / "hero-raw.gif"
    palette_path = Path(tempfile.gettempdir()) / "hero-palette.png"
    packed = out_dir / "hero.gif"
    low_frames[0].save(raw, save_all=True, append_images=low_frames[1:], duration=100, loop=0, optimize=False, disposal=2)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw), "-vf", "fps=10,palettegen=stats_mode=diff:max_colors=96", "-update", "1", str(palette_path)],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw),
            "-i",
            str(palette_path),
            "-lavfi",
            "fps=10[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=2:diff_mode=rectangle",
            str(packed),
        ],
        check=True,
        capture_output=True,
    )
    print(f"hero {packed.stat().st_size} bytes title {title_ratio:.2f} subtitle {sub_ratio:.2f}")


if __name__ == "__main__":
    render()
