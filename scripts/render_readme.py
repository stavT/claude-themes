"""Compose the README banner and the showcase plate from the approved window."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "docs" / "fonts" / "JetBrainsMono-Regular.ttf"
WINDOW = ROOT / "docs" / "previews" / "spock-window.png"
BG = (11, 16, 32)
FG = (214, 228, 240)
ACCENT = (126, 182, 217)


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size)


def banner() -> None:
    canvas = Image.new("RGB", (1600, 560), BG)
    window = Image.open(WINDOW).convert("RGB")
    window.thumbnail((900, 506))
    x = 1600 - window.width - 48
    y = (560 - window.height) // 2
    canvas.paste(window, (x, y))
    draw = ImageDraw.Draw(canvas)
    draw.text((56, 150), "CLI themes", font=_font(68), fill=FG)
    draw.text(
        (56, 250),
        "Give every Claude Code session\nits own world, so you always\nknow which one you're in.",
        font=_font(24),
        fill=ACCENT,
        spacing=10,
    )
    canvas.save(ROOT / "docs" / "banner.png")


def showcase() -> None:
    canvas = Image.new("RGB", (1080, 680), BG)
    window = Image.open(WINDOW).convert("RGB")
    canvas.paste(window, (60, 48))
    draw = ImageDraw.Draw(canvas)
    draw.text((60, 612), "spock", font=_font(24), fill=FG)
    canvas.save(ROOT / "docs" / "showcase.png")


def main() -> None:
    banner()
    showcase()


if __name__ == "__main__":
    main()
