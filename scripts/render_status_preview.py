#!/usr/bin/env python3
"""README windows from the real status-line ANSI on the Terminal.app wallpaper.

The photograph is the darkened copy the .terminal profile points at. The glyphs
are the bytes statusline.main writes. Nothing else is drawn into the session.
"""

import io
import json
import shutil
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from themes_cli.statusline import main as status_main

PREVIEW = ROOT / "docs" / "previews"
FONT = ROOT / "docs" / "fonts" / "JetBrainsMono-Regular.ttf"
EMOJI = ROOT / "docs" / "fonts" / "NotoEmoji-Salute.ttf"
MARKS = ROOT / "docs" / "fonts" / "ThemeMarks.ttf"
WAVE = ROOT / "docs" / "fonts" / "WaveMark.ttf"
WIDTH, HEIGHT = 960, 540
CHAR_W, CHAR_H = 8, 18
THEMES = ("spock", "great-wave", "rebel", "dune", "drone")
MARK = {0x2728, 0x1F3DC, 0xFE0F, 0x1F681, 0x1F596, 0x1F30A}


def _font(char: str, size: int) -> ImageFont.FreeTypeFont:
    code = ord(char)
    if code == 0x1F30A:
        path = WAVE
    elif code in MARK or code >= 0x1F300:
        path = EMOJI if code == 0x1F596 else MARKS
    else:
        path = FONT
    return ImageFont.truetype(str(path), size)


def _cells(line: str):
    cells = []
    fg = bg = None
    index = 0
    while index < len(line):
        if line.startswith("\033[", index):
            end = line.find("m", index)
            parts = line[index + 2 : end].split(";")
            index = end + 1
            cursor = 0
            while cursor < len(parts):
                if parts[cursor] == "0":
                    fg = bg = None
                    cursor += 1
                elif parts[cursor] == "38" and cursor + 4 < len(parts) and parts[cursor + 1] == "2":
                    fg = tuple(int(part) for part in parts[cursor + 2 : cursor + 5])
                    cursor += 5
                elif parts[cursor] == "48" and cursor + 4 < len(parts) and parts[cursor + 1] == "2":
                    bg = tuple(int(part) for part in parts[cursor + 2 : cursor + 5])
                    cursor += 5
                else:
                    cursor += 1
            continue
        cells.append((line[index], fg, bg))
        index += 1
    return cells


def _status_output(theme_id: str, tmp: Path) -> str:
    home = tmp / theme_id
    if home.exists():
        shutil.rmtree(home)
    theme_path = home / ".ambiance" / "themes" / theme_id / "theme.json"
    theme_path.parent.mkdir(parents=True)
    shutil.copy(ROOT / "pack" / theme_id / "theme.json", theme_path)
    theme = json.loads(theme_path.read_text())
    state = home / ".themes" / "active.json"
    state.parent.mkdir(parents=True)
    state.write_text(
        json.dumps(
            {
                "id": theme_id,
                "emoji": theme["emoji"],
                "name": theme["name"],
                "idle": theme["status"]["idle"],
                "accent": theme["colors"]["accent"],
                "secondary": theme["colors"]["secondary"],
                "muted": theme["colors"]["muted"],
                "banner": "full",
                "bannerAt": 0,
                "chrome": "window",
                "activities": theme["status"].get("activities") or [],
            }
        )
    )
    previous_in, previous_state, previous_columns = sys.stdin, sys.stdout, __import__("os").environ.get("COLUMNS")
    sys.stdin = io.StringIO('{"cwd": "/tmp/not-a-theme-repo", "model": {"display_name": "Opus"}}')
    buffer = io.StringIO()
    sys.stdout = buffer
    __import__("os").environ["THEMES_STATE"] = str(state)
    __import__("os").environ["COLUMNS"] = "100"
    try:
        status_main()
    finally:
        sys.stdin = previous_in
        sys.stdout = previous_state
        if previous_columns is None:
            __import__("os").environ.pop("COLUMNS", None)
        else:
            __import__("os").environ["COLUMNS"] = previous_columns
    return buffer.getvalue()


def _cover(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGB")
    scale = max(WIDTH / image.width, HEIGHT / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - WIDTH) // 2)
    top = max(0, (resized.height - HEIGHT) // 6)
    return resized.crop((left, top, left + WIDTH, top + HEIGHT))


def _paint(image: Image.Image, ansi: str) -> None:
    lines = [line for line in ansi.splitlines() if line]
    draw = ImageDraw.Draw(image)
    top = HEIGHT - 16 - len(lines) * CHAR_H
    for row, line in enumerate(lines):
        x = 20
        y = top + row * CHAR_H
        for char, fg, bg in _cells(line):
            if x + CHAR_W > WIDTH - 8:
                break
            if char == "▀":
                if fg:
                    draw.rectangle((x, y, x + CHAR_W - 1, y + CHAR_H // 2 - 1), fill=fg)
                if bg:
                    draw.rectangle((x, y + CHAR_H // 2, x + CHAR_W - 1, y + CHAR_H - 1), fill=bg)
            elif char == "▄":
                if bg:
                    draw.rectangle((x, y, x + CHAR_W - 1, y + CHAR_H // 2 - 1), fill=bg)
                if fg:
                    draw.rectangle((x, y + CHAR_H // 2, x + CHAR_W - 1, y + CHAR_H - 1), fill=fg)
            else:
                code = ord(char)
                if unicodedata.combining(char) or 0xFE00 <= code <= 0xFE0F:
                    continue
                if bg:
                    draw.rectangle((x, y, x + CHAR_W - 1, y + CHAR_H - 1), fill=bg)
                if char != " " and fg:
                    try:
                        draw.text((x, y - 1), char, font=_font(char, 14), fill=fg)
                    except (ValueError, OSError):
                        pass
            x += CHAR_W


def _window(theme_id: str, tmp: Path) -> Image.Image:
    wallpaper = ROOT / "pack" / theme_id / "assets" / "wallpaper-terminal.jpg"
    image = _cover(wallpaper)
    _paint(image, _status_output(theme_id, tmp))
    return image


def _showcase(paths: list[tuple[str, Path, str]]) -> None:
    cell_w, cell_h = 520, 292
    gap_x, gap_y = 28, 36
    margin = 40
    caption_h = 44
    width = margin * 2 + cell_w * 3 + gap_x * 2
    height = margin * 2 + (cell_h + caption_h) * 2 + gap_y
    canvas = Image.new("RGB", (width, height), (8, 10, 22))
    font = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Regular.ttf", 26)
    positions = [(margin + index * (cell_w + gap_x), margin) for index in range(3)]
    row2 = margin + (width - margin * 2 - (cell_w * 2 + gap_x)) // 2
    top2 = margin + cell_h + caption_h + gap_y
    positions.append((row2, top2))
    positions.append((row2 + cell_w + gap_x, top2))
    for (name, path, accent), (x, y) in zip(paths, positions):
        window = Image.open(path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        mask = Image.new("L", (cell_w, cell_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, cell_w - 1, cell_h - 1), radius=18, fill=255)
        canvas.paste(window, (x, y), mask)
        draw = ImageDraw.Draw(canvas)
        red, green, blue = (int(accent[i : i + 2], 16) for i in (1, 3, 5))
        draw.rectangle((x, y + cell_h + 10, x + 36, y + cell_h + 14), fill=(red, green, blue))
        draw.text((x + 46, y + cell_h + 4), name, font=font, fill=(236, 232, 224))
    out = ROOT / "docs" / "showcase.png"
    canvas.save(out, quality=92)
    print(f"showcase {canvas.size[0]}x{canvas.size[1]}")


def main() -> None:
    import tempfile

    PREVIEW.mkdir(parents=True, exist_ok=True)
    # Keep the committed Terminal.app photographs in step with this brightness.
    for theme_id in THEMES:
        source = ROOT / "pack" / theme_id / "assets" / "wallpaper.jpg"
        dark = ImageEnhance.Brightness(Image.open(source).convert("RGB")).enhance(0.38)
        dark.save(ROOT / "pack" / theme_id / "assets" / "wallpaper-terminal.jpg", quality=85, optimize=True)
    names = {
        "spock": ("Spock", "#7EB6D9"),
        "great-wave": ("Great Wave", "#7EB4D6"),
        "rebel": ("Rebel", "#E07A3D"),
        "dune": ("Dune", "#D4A054"),
        "drone": ("Drone", "#5ED0D8"),
    }
    paths = []
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for theme_id in THEMES:
            image = _window(theme_id, folder)
            dest = PREVIEW / f"{theme_id}-window.png"
            image.save(dest)
            print(f"{theme_id} {dest.stat().st_size}")
            label, accent = names[theme_id]
            paths.append((label, dest, accent))
    _showcase(paths)


if __name__ == "__main__":
    main()
