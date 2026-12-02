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


def _mean_channel(image: Image.Image) -> float:
    pixels = list(image.getdata())
    total = sum(red + green + blue for red, green, blue in pixels)
    return total / (len(pixels) * 3 * 255)


def test_wallpapers_are_dark_on_the_left():
    root = Path("pack")
    for theme_id in ("tardis", "rebel", "dune", "monolith", "jungle"):
        path = root / theme_id / "assets" / "wallpaper.jpg"
        assert path.is_file()
        assert path.stat().st_size < 1_000_000
        image = Image.open(path)
        assert image.size == (2560, 1440)
        assert _luminance(image.convert("RGB")) < 0.06


def test_spock_wallpaper_is_a_graded_photo():
    from themes_cli.color import contrast

    path = Path("pack/spock/assets/wallpaper.jpg")
    assert path.stat().st_size < 600_000
    image = Image.open(path).convert("RGB")
    assert image.size == (2560, 1440)
    sky = image.crop((40, 40, 800, 500))
    planet = image.crop((1500, 800, 2480, 1400))
    assert _mean_channel(sky) < 0.08
    assert 0.10 < _mean_channel(planet) < 0.28
    reds = [pixel[0] for pixel in planet.getdata()]
    blues = [pixel[2] for pixel in planet.getdata()]
    assert sum(reds) > sum(blues) * 1.4
    sky_pixels = list(sky.getdata())
    count = len(sky_pixels)
    average = tuple(int(sum(pixel[channel] for pixel in sky_pixels) / count) for channel in range(3))
    sky_hex = "#{:02X}{:02X}{:02X}".format(*average)
    assert contrast("#D6E4F0", sky_hex) >= 4.5


def test_great_wave_wallpaper_is_a_full_bleed_print():
    from themes_cli.color import contrast

    path = Path("pack/great-wave/assets/wallpaper.jpg")
    assert path.stat().st_size < 1_000_000
    image = Image.open(path).convert("RGB")
    assert image.size == (2560, 1440)
    sky = image.crop((40, 80, 700, 360))
    pixels = list(sky.getdata())
    average = tuple(int(sum(pixel[channel] for pixel in pixels) / len(pixels)) for channel in range(3))
    sky_hex = "#{:02X}{:02X}{:02X}".format(*average)
    assert contrast("#F3E6D0", sky_hex) >= 4.5
    assert len(set(pixels[::20])) > 40
