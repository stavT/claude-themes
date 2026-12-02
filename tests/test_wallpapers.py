from pathlib import Path

from PIL import Image

from themes_cli.color import _linear


def _luminance(image: Image.Image) -> float:
    left = image.crop((0, 0, int(image.width * 0.4), image.height))
    pixels = list(left.getdata())
    total = 0.0
    for red, green, blue in pixels:
        total += 0.2126 * _linear(red) + 0.7152 * _linear(green) + 0.0722 * _linear(blue)
    return total / len(pixels)


def test_wallpapers_are_dark_on_the_left():
    root = Path("pack")
    for theme_id in ("spock", "tardis", "rebel", "dune", "monolith", "jungle"):
        path = root / theme_id / "assets" / "wallpaper.jpg"
        assert path.is_file()
        assert path.stat().st_size < 1_000_000
        image = Image.open(path)
        assert image.size == (2560, 1440)
        assert _luminance(image.convert("RGB")) < 0.06
