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


PIXEL = {
    "S": ("01110", "10001", "01110", "00001", "01110"),
    "P": ("11110", "10001", "11110", "10000", "10000"),
    "O": ("01110", "10001", "10001", "10001", "01110"),
    "C": ("01111", "10000", "10000", "10000", "01111"),
    "K": ("10001", "10010", "11100", "10010", "10001"),
}


def _pixel_word(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, scale: int, fill: str) -> None:
    cursor = x
    for char in text:
        glyph = PIXEL.get(char)
        if glyph is None:
            cursor += 4 * scale
            continue
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    draw.rectangle(
                        (cursor + col * scale, y + row * scale, cursor + (col + 1) * scale - 1, y + (row + 1) * scale - 1),
                        fill=fill,
                    )
        cursor += (len(glyph[0]) + 1) * scale


def hero(doc: dict) -> None:
    image = Image.new("RGB", (1600, 520), "#0B1020")
    draw = ImageDraw.Draw(image)
    art = frame_image(doc, 8, 11)
    image.paste(art, (680, 16))
    _pixel_word(draw, "SPOCK", 48, 70, 8, "#D6E4F0")
    draw.text((52, 150), "A bridge window and a ship on a nebula.", fill="#7EB6D9", font=font(22))
    draw.text((52, 196), "claude plugin install theme@claude-themes", fill="#C4A574", font=font(20))
    draw.rectangle((0, 456, 1599, 519), fill="#101828")
    draw.rounded_rectangle((24, 472, 150, 504), radius=6, fill="#7EB6D9")
    draw.text((36, 478), "bridge", fill="#0B1020", font=font(18))
    draw.rounded_rectangle((166, 472, 430, 504), radius=6, fill="#1C2A40")
    draw.text((178, 478), "logic is intact", fill="#C4A574", font=font(18))
    draw.text((450, 478), "Opus   ·   themes   ·   main   ·   12%", fill="#7A8BA3", font=font(18))
    image.save(DOCS / "hero.png")


def banner(doc: dict) -> None:
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    frame_image(doc, -1, 8).save(PREVIEWS / "spock-banner.png")
    wall = Image.open(ROOT / "pack" / "spock" / "assets" / "wallpaper.jpg").convert("RGB")
    left = int(wall.width * 0.58)
    wall.crop((left, 0, wall.width, wall.height)).resize((480, 270), Image.Resampling.LANCZOS).save(
        PREVIEWS / "spock-scene.jpg", "JPEG", quality=90
    )


def _pill_box(draw, text, x, y, foreground, background, body) -> int:
    pad = int(body.getlength(" "))
    width = int(body.getlength(text)) + pad * 2
    draw.rounded_rectangle((x, y, x + width, y + 36), radius=8, fill=background)
    draw.text((x + pad, y + 6), text, fill=foreground, font=body)
    return width


def terminal(doc: dict) -> None:
    image = Image.new("RGB", (980, 720), "#070B12")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((16, 16, 964, 704), radius=14, fill="#0B1020")
    draw.ellipse((36, 32, 50, 46), fill="#E06B6B")
    draw.ellipse((58, 32, 72, 46), fill="#E6C36A")
    draw.ellipse((80, 32, 94, 46), fill="#7DCEA0")
    art = frame_image(doc, 6, 6)
    image.paste(art, (36, 58))
    body = font(18)
    small = font(16)
    draw.text((36, 300), "The trace crosses the glass once per loop.", fill="#D6E4F0", font=body)
    draw.text((36, 336), "✶  Sweeping the scanner", fill="#7EB6D9", font=body)
    draw.rounded_rectangle((36, 400, 760, 468), radius=10, outline="#7EB6D9", width=2)
    draw.text((52, 422), ">  How does the scanner sweep land?", fill="#D6E4F0", font=body)
    cursor = 36
    y = 488
    cursor += _pill_box(draw, "Spock", cursor, y, "#0B1020", "#7EB6D9", small) + 8
    cursor += _pill_box(draw, "bridge", cursor, y, "#0B1020", "#7EB6D9", small) + 8
    cursor += _pill_box(draw, "logic is intact", cursor, y, "#C4A574", "#1C2A40", small) + 12
    draw.text((cursor, y + 6), "Opus   ·   themes   ·   12%", fill="#7A8BA3", font=small)
    image.save(PREVIEWS / "terminal-spock.png")
    _mood_card("The result matches.", "#042018", "#7DCEA0", PREVIEWS / "spock-mood-proud.png")
    _mood_card("The hypothesis does not hold.", "#2A1408", "#E6C36A", PREVIEWS / "spock-mood-angry.png")


def _mood_card(phrase: str, foreground: str, background: str, path: Path) -> None:
    body = font(20)
    image = Image.new("RGB", (860, 72), "#0B1020")
    draw = ImageDraw.Draw(image)
    cursor = 16
    cursor += _pill_box(draw, "Spock", cursor, 18, "#0B1020", "#7EB6D9", body) + 10
    cursor += _pill_box(draw, "bridge", cursor, 18, "#0B1020", "#7EB6D9", body) + 10
    _pill_box(draw, phrase, cursor, 18, foreground, background, body)
    image.save(path)


def _shader_frame(moment: float, width: int = 800, height: int = 280) -> Image.Image:
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    for y in range(height):
        uvy = (y + 0.5) / height
        for x in range(width):
            uvx = (x + 0.5) / width
            red, green, blue = 0.02 + 0.04 * uvy, 0.035 + 0.05 * uvy, 0.07 + 0.09 * uvy
            for layer in range(3):
                depth = layer + 1
                scale = 22.0 + layer * 28.0
                px = uvx * scale + moment * 0.015 * depth
                py = uvy * scale * 0.55 + moment * 0.006 * layer
                cell_x, cell_y = math.floor(px), math.floor(py)
                n = math.sin(cell_x * 12.9898 + cell_y * 78.233) * 43758.5453
                n -= math.floor(n)
                local_x, local_y = px - cell_x - 0.5, py - cell_y - 0.5
                twinkle = 0.35 + 0.65 * math.sin(moment * (1.1 + 0.4 * depth) + n * 18.0)
                dist = math.sqrt(local_x * local_x + local_y * local_y)
                radius = 0.11 / depth
                star = max(0.0, min(1.0, (radius - dist) / radius)) * (1.0 if n >= 0.78 + 0.04 * layer else 0.0) * twinkle
                gain = 0.38 + 0.16 * depth
                red += 0.78 * star * gain
                green += 0.86 * star * gain
                blue += 1.0 * star * gain
            band = abs(uvy - 0.46 - 0.035 * math.sin(uvx * 5.0 + moment * 0.3))
            streak = max(0.0, min(1.0, (0.018 - band) / 0.018)) * (0.4 + 0.6 * ((uvx * 2.5 - moment * 0.15) % 1.0))
            red += 0.30 * streak * 0.22
            green += 0.45 * streak * 0.22
            blue += 0.72 * streak * 0.22
            pixels[x, y] = tuple(int(max(0.0, min(1.0, channel)) * 255) for channel in (red, green, blue))
    return image


def shader_still() -> None:
    frames = [_shader_frame(moment) for moment in (0.0, 0.8, 1.6)]
    still = frames[1].copy()
    draw = ImageDraw.Draw(still)
    body = font(22)
    draw.text((36, 96), "The conclusion follows from the data.", fill="#D6E4F0", font=body)
    draw.text((36, 136), "Sweeping the scanner", fill="#7EB6D9", font=body)
    draw.text((36, 176), "themes  ·  main  ·  12%", fill="#7A8BA3", font=font(18))
    still.save(PREVIEWS / "spock-shader.png")
    strip = Image.new("RGB", (frames[0].width, frames[0].height * 3 + 16), "#070B16")
    for index, frame in enumerate(frames):
        strip.paste(frame, (0, index * (frame.height + 8)))
    strip.save(PREVIEWS / "spock-shader-strip.png")
    frames[0].save(PREVIEWS / "spock-shader.gif", save_all=True, append_images=frames[1:], duration=280, loop=0)


def main() -> None:
    doc = theme()
    hero(doc)
    banner(doc)
    terminal(doc)
    shader_still()
    print("wrote spock showcase stills")


if __name__ == "__main__":
    main()
