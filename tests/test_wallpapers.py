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
    for theme_id in ("rebel", "dune", "drone"):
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
    scale = 2560 / 960
    # Window text runs, in 960×540 coordinates, with the color actually drawn there.
    bands = (
        (28, 52, 128, 18, "#7EB4D6"),
        (28, 74, 154, 16, "#8AA0AE"),
        (28, 104, 164, 18, "#F3E6D0"),
        (28, 140, 195, 18, "#7EB4D6"),
        (142, 282, 280, 18, "#7EB4D6"),
        (142, 300, 260, 16, "#F3E6D0"),
        (142, 318, 240, 16, "#8AA0AE"),
        (28, 408, 164, 18, "#F3E6D0"),
        (50, 488, 226, 18, "#7EB4D6"),
        (842, 488, 90, 18, "#7EB4D6"),
        (815, 512, 117, 16, "#8AA0AE"),
    )
    pixels = image.load()
    for left, top, width, height, color in bands:
        worst = 99.0
        for y in range(int(top * scale), min(image.height, int((top + height) * scale))):
            for x in range(int(left * scale), min(image.width, int((left + width) * scale))):
                red, green, blue = pixels[x, y]
                worst = min(worst, contrast(color, f"#{red:02X}{green:02X}{blue:02X}"))
        assert worst >= 4.5, (left, top, color, worst)


def test_window_themes_clear_text_on_their_worst_pixel():
    from themes_cli.color import contrast

    # Card origins follow render_window: scale from a 112px mascot, bottom at y=368.
    specs = {
        "rebel": (64, 28, "#E07A3D", "#A89880", "#F0E6D2"),
        "dune": (58, 40, "#D4A054", "#B7A48A", "#F3E6C8"),
        "drone": (64, 22, "#5ED0D8", "#8AA8B0", "#E6F4F6"),
    }
    scale = 2560 / 960
    for theme_id, (width, height, accent, muted, fg) in specs.items():
        image = Image.open(Path("pack") / theme_id / "assets" / "wallpaper.jpg").convert("RGB")
        pixels = image.load()
        cell = max(2, round(104 / width))
        card_x = 28 + width * cell
        card_y = 368 - height * cell
        bands = (
            (28, 74, 180, 16, muted),
            (28, 140, 220, 18, accent),
            (card_x, card_y, 360, 18, accent),
            (card_x, card_y + 36, 250, 16, muted),
            (28, 408, 180, 18, fg),
            (800, 488, 140, 18, accent),
            (790, 512, 150, 16, muted),
        )
        for left, top, band_w, band_h, color in bands:
            worst = 99.0
            for y in range(int(top * scale), min(image.height, int((top + band_h) * scale))):
                for x in range(int(left * scale), min(image.width, int((left + band_w) * scale))):
                    red, green, blue = pixels[x, y]
                    worst = min(worst, contrast(color, f"#{red:02X}{green:02X}{blue:02X}"))
            assert worst >= 4.5, (theme_id, left, top, worst)
