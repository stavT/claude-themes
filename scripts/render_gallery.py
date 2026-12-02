#!/usr/bin/env python3
"""Render README gallery images from the committed themes."""

import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "pack"
OUT = ROOT / "docs" / "previews"
IDS = ("spock", "tardis", "rebel", "dune", "monolith", "jungle")


def load(theme_id: str) -> dict:
    return json.loads((PACK / theme_id / "theme.json").read_text())


def banner_image(theme: dict, scale: int = 12) -> Image.Image:
    frame = theme["pixelArt"]["frames"][0]
    palette = theme["pixelArt"]["palette"]
    background = theme["terminal"]["background"]
    height = len(frame) * scale
    width = len(frame[0]) * scale
    image = Image.new("RGB", (width, height), background)
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(frame):
        for x, char in enumerate(row):
            if char == ".":
                continue
            draw.rectangle(
                (x * scale, y * scale, (x + 1) * scale - 1, (y + 1) * scale - 1),
                fill=palette[char],
            )
    return image


def scene(theme_id: str) -> Image.Image:
    image = Image.open(PACK / theme_id / "assets" / "wallpaper.jpg").convert("RGB")
    width, height = image.size
    left = int(width * 0.58)
    return image.crop((left, 0, width, height)).resize((480, 270), Image.Resampling.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cards = []
    frames_for_gif = []
    for theme_id in IDS:
        theme = load(theme_id)
        banner = banner_image(theme)
        banner.save(OUT / f"{theme_id}-banner.png")
        picture = scene(theme_id)
        picture.save(OUT / f"{theme_id}-scene.jpg", "JPEG", quality=90)
        cards.append((theme["name"], banner, picture))
        cycle = []
        for frame_index, _frame in enumerate(theme["pixelArt"]["frames"]):
            themed = dict(theme)
            themed["pixelArt"] = dict(theme["pixelArt"])
            themed["pixelArt"]["frames"] = [theme["pixelArt"]["frames"][frame_index]]
            cycle.append(banner_image(themed, scale=8))
        frames_for_gif.append(cycle)

    hero = Image.new("RGB", (1440, 520), "#0B1020")
    draw = ImageDraw.Draw(hero)
    slot = 230
    for index, (name, banner, picture) in enumerate(cards):
        x = 20 + index * slot
        hero.paste(picture.resize((210, 118), Image.Resampling.LANCZOS), (x, 150))
        hero.paste(banner.resize((200, 120), Image.Resampling.NEAREST), (x + 5, 290))
        draw.text((x + 8, 430), name, fill="#F3E6C8")
    hero.save(ROOT / "docs" / "hero.png")

    gif_frames = []
    for step in range(4):
        sheet = Image.new("RGB", (1200, 140), "#0B1020")
        for index, cycle in enumerate(frames_for_gif):
            sheet.paste(cycle[step], (12 + index * 198, 16))
        gif_frames.append(sheet)
    spock = load("spock")
    card = Image.new("RGB", (720, 280), spock["terminal"]["background"])
    card.paste(banner_image(spock, scale=10), (24, 24))
    pen = ImageDraw.Draw(card)
    pen.text((28, 200), "Spock  ·  logic is intact  ·  themes  ·  main  ·  12%", fill=spock["colors"]["accent"])
    card.save(OUT / "terminal-spock.png")
    gif_frames[0].save(
        ROOT / "docs" / "demo.gif",
        save_all=True,
        append_images=gif_frames[1:],
        duration=250,
        loop=0,
        optimize=True,
    )
    print("docs/hero.png")
    print("docs/demo.gif")


if __name__ == "__main__":
    main()
