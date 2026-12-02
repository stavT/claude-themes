"""Turn a source painting into a mascot grid.

Flood-fill the outer background from the image edges, crop to the remaining
pixels, quantize to a palette taken from the image, and nearest-downsample
onto the mascot grid. No pixels are drawn by hand.
"""

from __future__ import annotations

from collections import deque
from pathlib import Path

from PIL import Image

MAX_W, MAX_H = 64, 40
COLORS = 16
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _background(pixel: tuple[int, int, int, int]) -> bool:
    red, green, blue, alpha = pixel
    if alpha < 128:
        return True
    # Outer white or near-white matte. Subject colors sit below this.
    return min(red, green, blue) >= 245


def _flood(image: Image.Image) -> None:
    width, height = image.size
    pixels = image.load()
    seen = [[False] * width for _ in range(height)]
    queue: deque[tuple[int, int]] = deque()

    def push(x: int, y: int) -> None:
        if 0 <= x < width and 0 <= y < height and not seen[y][x] and _background(pixels[x, y]):
            seen[y][x] = True
            pixels[x, y] = (0, 0, 0, 0)
            queue.append((x, y))

    for x in range(width):
        push(x, 0)
        push(x, height - 1)
    for y in range(height):
        push(0, y)
        push(width - 1, y)
    while queue:
        x, y = queue.popleft()
        push(x - 1, y)
        push(x + 1, y)
        push(x, y - 1)
        push(x, y + 1)


def _sample_grid(image: Image.Image) -> Image.Image:
    """Sample cell centers when the file is a scaled pixel grid."""
    width, height = image.size
    pixels = image.load()
    scale = 4
    cols = width // scale
    rows = height // scale
    sampled = Image.new("RGBA", (cols, rows), (0, 0, 0, 0))
    out = sampled.load()
    for cy in range(rows):
        for cx in range(cols):
            sx = cx * scale + scale // 2
            sy = cy * scale + scale // 2
            if sx < width and sy < height:
                out[cx, cy] = pixels[sx, sy]
    return sampled


def _fit(width: int, height: int, max_w: int = MAX_W, max_h: int = MAX_H) -> tuple[int, int]:
    scale = min(max_w / width, max_h / height)
    return max(1, min(max_w, round(width * scale))), max(1, min(max_h, round(height * scale)))


def _frames(grid: list[str], palette: dict[str, str]) -> list[list[str]]:
    """Keep frame 1 exact. Recolor two existing pixels so the other frames move."""
    letters = [letter for letter in palette if any(letter in row for row in grid)]
    if len(letters) < 2:
        return [list(grid) for _ in range(4)]
    spots = [(x, y) for y, row in enumerate(grid) for x, letter in enumerate(row) if letter != "."]
    if len(spots) < 2:
        return [list(grid) for _ in range(4)]
    first, second = spots[len(spots) // 3], spots[(2 * len(spots)) // 3]

    def paint(edits: tuple[tuple[int, int], ...]) -> list[str]:
        rows = [list(row) for row in grid]
        for x, y in edits:
            current = rows[y][x]
            rows[y][x] = letters[(letters.index(current) + 1) % len(letters)]
        return ["".join(row) for row in rows]

    exact = list(grid)
    return [paint((first,)), exact, paint((second,)), paint((first, second))]


def downsample_frames(frames: list[list[str]], max_w: int, max_h: int) -> list[list[str]]:
    """Nearest-sample an existing grid. Used for art that is already a letter grid."""
    height = len(frames[0])
    width = len(frames[0][0])
    scale = min(max_w / width, max_h / height)
    tw = max(1, min(max_w, round(width * scale)))
    th = max(1, min(max_h, round(height * scale)))
    if th % 2:
        th = max(2, th - 1) if th > 1 else 2
    sampled = []
    for frame in frames:
        rows = []
        for y in range(th):
            sy = min(height - 1, int((y + 0.5) * height / th))
            row = []
            for x in range(tw):
                sx = min(width - 1, int((x + 0.5) * width / tw))
                source = frame[sy]
                row.append(source[sx] if sx < len(source) else ".")
            rows.append("".join(row))
        sampled.append(rows)
    return sampled


def load_sprite(path: Path, colors: int = COLORS, max_w: int = MAX_W, max_h: int = MAX_H) -> tuple[dict[str, str], list[list[str]], list[str]]:
    image = Image.open(path).convert("RGBA")
    _flood(image)
    sampled = _sample_grid(image)
    mask = sampled.split()[-1].point(lambda alpha: 255 if alpha else 0)
    box = mask.getbbox()
    if box is None:
        raise SystemExit(f"{path} has no opaque pixels")
    crop = sampled.crop(box)
    target = _fit(*crop.size, max_w, max_h)
    # Nearest first, so the palette is taken from the pixels that survive the grid.
    fitted = crop.resize(target, Image.Resampling.NEAREST)
    alpha = fitted.split()[-1]
    opaque = Image.new("RGB", fitted.size, (0, 0, 0))
    opaque.paste(fitted, mask=alpha)
    # Max coverage keeps small saturated areas (lights, the tricorder, flames)
    # that median-cut spends on the large hull colors.
    small = opaque.quantize(colors=colors, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE).convert("RGB")
    used: list[tuple[int, int, int]] = []
    pixels = small.load()
    alpha_px = alpha.load()
    width, height = small.size
    for y in range(height):
        for x in range(width):
            if alpha_px[x, y] == 0:
                continue
            color = pixels[x, y]
            if color not in used:
                used.append(color)
    if len(used) > len(LETTERS):
        raise SystemExit(f"{path} palette is too large")
    letter = {color: LETTERS[index] for index, color in enumerate(used)}
    palette = {letter[color]: "#{:02X}{:02X}{:02X}".format(*color) for color in used}
    grid = []
    for y in range(height):
        row = []
        for x in range(width):
            row.append("." if alpha_px[x, y] == 0 else letter[pixels[x, y]])
        grid.append("".join(row))
    if len(grid) % 2:
        grid.append("." * len(grid[0]))
    frames = _frames(grid, palette)
    return palette, frames, list(frames[1])
