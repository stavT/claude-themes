#!/usr/bin/env python3
"""Composite the Spock window mock, mascot thumbnail, and session GIF.

These frames are drawn here. They are not a recording of Ghostty or Claude Code.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from spock_scene import enterprise

FONT_PATH = ROOT / "docs" / "fonts" / "JetBrainsMono-Regular.ttf"
SYMBOL_PATH = ROOT / "docs" / "fonts" / "NotoSansSymbols2-Asterisk.ttf"
EMOJI_PATH = ROOT / "docs" / "fonts" / "NotoEmoji-Salute.ttf"
ASTERISK = "\u273b"
SALUTE = "\U0001f596"
WALLPAPER = ROOT / "pack" / "spock" / "assets" / "wallpaper.jpg"
THEME = json.loads((ROOT / "pack" / "spock" / "theme.json").read_text())
WIDTH, HEIGHT = 960, 540
PALETTE, FRAMES, _ERROR = enterprise()

FG = (214, 228, 240)
ACCENT = (126, 182, 217)
SECONDARY = (196, 165, 116)
MUTED = (122, 139, 163)
AMBER = (230, 195, 106)
GREEN = (125, 206, 160)
RED = (224, 107, 107)


def font_path(char: str) -> Path:
    if char == ASTERISK:
        return SYMBOL_PATH
    if char == SALUTE:
        return EMOJI_PATH
    return FONT_PATH


def font(size: int, char: str = "A") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(font_path(char)), size)


def cover(path: Path, size: tuple[int, int]) -> Image.Image:
    image = Image.open(path).convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - size[0]) // 2)
    top = max(0, (resized.height - size[1]) // 6)
    return resized.crop((left, top, left + size[0], top + size[1]))


def pixel(letter: str):
    if letter == ".":
        return None
    value = PALETTE[letter]
    raw = value.lstrip("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))


def blit_mascot(canvas: Image.Image, frame: list[str], origin: tuple[int, int], scale: int, solid: tuple[int, int, int] | None = None) -> None:
    draw = canvas.load()
    ox, oy = origin
    for y, row in enumerate(frame):
        for x, letter in enumerate(row):
            color = pixel(letter)
            if color is None:
                continue
            if solid is not None:
                color = solid
            for dy in range(scale):
                for dx in range(scale):
                    draw[ox + x * scale + dx, oy + y * scale + dy] = color


def line_width(draw: ImageDraw.ImageDraw, value: str, size: int) -> float:
    return sum(draw.textlength(char, font=font(size, char)) for char in value)


def text(draw: ImageDraw.ImageDraw, xy, value, fill, size):
    x, y = xy
    for char in value:
        face = font(size, char)
        draw.text((x, y), char, font=face, fill=fill)
        x += draw.textlength(char, font=face)


def window(state: dict) -> Image.Image:
    image = cover(WALLPAPER, (WIDTH, HEIGHT))
    shade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    veil = ImageDraw.Draw(shade)
    for y in range(HEIGHT - 70, HEIGHT):
        alpha = int(90 * (y - (HEIGHT - 70)) / 70)
        veil.line([(0, y), (WIDTH, y)], fill=(6, 8, 16, alpha))
    image = Image.alpha_composite(image.convert("RGBA"), shade).convert("RGB")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, WIDTH, 36), fill=(12, 16, 28))
    for index, color in enumerate(((224, 107, 107), (230, 195, 106), (125, 206, 160))):
        cx = 18 + index * 18
        draw.ellipse((cx, 12, cx + 12, 24), fill=color)
    title = "Claude · Spock — ~/projects/my-app"
    text(draw, ((WIDTH - line_width(draw, title, 14)) / 2, 10), title, FG, 14)
    text(draw, (28, 52), f"{ASTERISK} Claude Code", ACCENT, 16)
    text(draw, (28, 74), "~/projects/my-app", MUTED, 15)
    prompt = state.get("prompt", "")
    if prompt:
        text(draw, (28, 104), f"› {prompt}", FG, 16)
    body = state.get("body", "")
    body_color = state.get("body_color", FG)
    if body:
        text(draw, (28, 140), body, body_color, 16)
    frame = FRAMES[state.get("frame", 1)]
    scale = 4
    mascot_y = 312
    blit_mascot(image, frame, (28, mascot_y), scale)
    card_x = 28 + len(frame[0]) * scale + 18
    text(draw, (card_x, mascot_y + 8), "SPOCK", ACCENT, 16)
    tag = " · " + THEME["tagline"]
    text(draw, (card_x + line_width(draw, "SPOCK", 16), mascot_y + 8), tag, SECONDARY, 16)
    quote = state.get("quote", THEME["quotes"][0])
    text(draw, (card_x, mascot_y + 32), f"“{quote}”", FG, 15)
    text(draw, (card_x, mascot_y + 54), "/theme:set to switch · hide", MUTED, 14)
    rule = (90, 104, 128)
    draw.line((28, 400, WIDTH - 28, 400), fill=rule, width=1)
    typed = state.get("input", "")
    text(draw, (28, 410), f"› {typed}", FG, 16)
    draw.line((28, 442, WIDTH - 28, 442), fill=rule, width=1)
    phrase = state.get("phrase", "on the bridge")
    phrase_color = state.get("phrase_color", ACCENT)
    text(draw, (28, 492), f"{SALUTE} Spock · {phrase}", phrase_color, 15)
    right = f"{SALUTE} Spock"
    text(draw, (WIDTH - 28 - line_width(draw, right, 15), 492), right, ACCENT, 15)
    hint = "? for shortcuts"
    text(draw, (WIDTH - 28 - line_width(draw, hint, 13), 516), hint, MUTED, 13)
    return image


def _mascot_plate(frame: list[str], solid: tuple[int, int, int] | None = None) -> Image.Image:
    image = Image.new("RGB", (480, 270), (11, 16, 32))
    scale = 8
    width = len(frame[0]) * scale
    height = len(frame) * scale
    blit_mascot(image, frame, ((480 - width) // 2, (270 - height) // 2), scale, solid=solid)
    return image


def thumbnail() -> Image.Image:
    return _mascot_plate(FRAMES[1])


def silhouette() -> Image.Image:
    return _mascot_plate(FRAMES[1], solid=(236, 240, 246))


def main() -> None:
    preview_dir = ROOT / "docs" / "previews"
    preview_dir.mkdir(parents=True, exist_ok=True)
    still = window(
        {
            "prompt": "fix the login bug",
            "body": f"{ASTERISK} Computing the odds…",
            "body_color": ACCENT,
            "frame": 1,
            "phrase": "on the bridge",
        }
    )
    still.save(preview_dir / "spock-window.png")
    thumbnail().save(preview_dir / "spock-mascot.png")
    silhouette().save(preview_dir / "spock-silhouette.png")
    beats = [
        (16, {"frame": 0, "phrase": "on the bridge"}),
        (12, {"prompt": "fix the login bug", "frame": 1, "phrase": "at the science station"}),
        (8, {"prompt": "fix the login bug", "body": f"{ASTERISK} Considering the variables…", "body_color": ACCENT, "frame": 2, "phrase": "on the bridge"}),
        (8, {"prompt": "fix the login bug", "body": f"{ASTERISK} Discarding the unlikely…", "body_color": ACCENT, "frame": 3, "phrase": "at the science station"}),
        (8, {"prompt": "fix the login bug", "body": f"{ASTERISK} Checking the premise…", "body_color": ACCENT, "frame": 1, "phrase": "on the bridge"}),
        (8, {"prompt": "fix the login bug", "body": f"{ASTERISK} Sweeping the scanner…", "body_color": ACCENT, "frame": 2, "phrase": "at the science station"}),
        (16, {"prompt": "fix the login bug", "body": "The test failed.", "body_color": RED, "frame": 0, "phrase": "the hypothesis failed", "phrase_color": AMBER, "quote": THEME["quotes"][1]}),
        (16, {"prompt": "fix the login bug", "body": "The trace was one pixel off. Fixed.", "body_color": GREEN, "frame": 1, "phrase": "logic prevails", "phrase_color": GREEN, "quote": THEME["quotes"][0]}),
        (12, {"prompt": "fix the login bug", "body": "The trace was one pixel off. Fixed.", "body_color": GREEN, "input": "/theme:set", "frame": 2, "phrase": "logic prevails", "phrase_color": GREEN}),
        (12, {"prompt": "fix the login bug", "body": "The trace was one pixel off. Fixed.", "body_color": GREEN, "input": "/theme:set spock", "frame": 3, "phrase": "on the bridge"}),
    ]
    frames = []
    for count, state in beats:
        for step in range(count):
            shown = dict(state)
            shown["frame"] = (state.get("frame", 0) + step) % 4
            frames.append(window(shown).quantize(colors=48, method=Image.Quantize.MEDIANCUT))
    raw = ROOT / "docs" / "demo.gif"
    frames[0].save(
        raw,
        save_all=True,
        append_images=frames[1:],
        duration=250,
        loop=0,
        optimize=False,
        disposal=2,
    )
    import subprocess
    import tempfile

    palette = Path(tempfile.gettempdir()) / "spock-palette.png"
    packed = Path(tempfile.gettempdir()) / "spock-demo.gif"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw), "-vf", "fps=4,palettegen=stats_mode=diff:max_colors=192", "-update", "1", str(palette)],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw), "-i", str(palette),
            "-lavfi", "fps=4[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
            str(packed),
        ],
        check=True,
        capture_output=True,
    )
    packed.replace(raw)
    print(f"frames {len(frames)} seconds {len(frames) / 4:.1f} bytes {raw.stat().st_size}")


if __name__ == "__main__":
    main()
