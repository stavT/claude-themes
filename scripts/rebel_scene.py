"""X-wing for the Rebel theme.

Pixel art provided by the project author: a three-quarter view with open
S-foils, red stripes, a canopy, and engine flames. The outer background
is transparent.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
Lucasfilm or Disney.
"""

WIDTH, HEIGHT = 48, 28


def _blank():
    return [["."] * WIDTH for _ in range(HEIGHT)]


def _put(grid, x, y, color, force=False):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < WIDTH and 0 <= y < HEIGHT and (force or grid[y][x] == "."):
        grid[y][x] = color


def _wing(grid, x0, y0, x1, y1, thick):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    dx, dy = x1 - x0, y1 - y0
    length = max((dx * dx + dy * dy) ** 0.5, 0.001)
    px, py = -dy / length, dx / length
    for step in range(steps + 1):
        blend = step / steps
        cx = x0 + dx * blend
        cy = y0 + dy * blend
        for offset in range(-thick, thick + 1):
            if offset == 0:
                color = "r"
            elif offset < 0:
                color = "w"
            else:
                color = "u"
            _put(grid, cx + px * offset, cy + py * offset, color, force=True)


def _ship(flame: str) -> list[str]:
    grid = _blank()
    _wing(grid, 18, 12, 6, 3, 2)
    _wing(grid, 18, 16, 6, 24, 2)
    _wing(grid, 22, 12, 44, 3, 2)
    _wing(grid, 22, 16, 44, 24, 2)
    for y in range(HEIGHT):
        for x in range(14, 46):
            progress = (x - 14) / 30
            if progress > 1:
                continue
            half = 2.2 + (1 - progress) * 2.4
            if abs(y - 14) <= half:
                shade = "m" if y > 14 else "w"
                if abs(y - 14) < 0.8 and 18 < x < 40:
                    shade = "r"
                _put(grid, x, y, shade, force=True)
    _put(grid, 45, 14, "w", force=True)
    _put(grid, 46, 14, "h", force=True)
    for y in range(9, 14):
        for x in range(28, 36):
            if abs(y - 11) + (x - 28) * 0.15 < 3.2:
                _put(grid, x, y, "c", force=True)
    _put(grid, 31, 10, "b", force=True)
    _put(grid, 32, 10, "b", force=True)
    _put(grid, 33, 11, "h", force=True)
    length = {"E": 7, "e": 5, ".": 2}[flame]
    for cy in (10, 18):
        for y in range(cy - 2, cy + 3):
            for x in range(10, 16):
                if (x - 13) ** 2 + (y - cy) ** 2 <= 6:
                    _put(grid, x, y, "n", force=True)
        _put(grid, 13, cy, "k", force=True)
        for index in range(length):
            color = "E" if index < 2 else ("e" if index < 5 else "f")
            _put(grid, 9 - index, cy, color, force=True)
            if index < length - 2 and flame != ".":
                _put(grid, 9 - index, cy - 1, "e", force=True)
                _put(grid, 9 - index, cy + 1, "f", force=True)
    return ["".join(row) for row in grid]


def fighter():
    palette = {
        "w": "#ECE4D6",
        "m": "#B0A494",
        "u": "#5C544C",
        "k": "#1C1C20",
        "r": "#C43028",
        "c": "#243A4E",
        "b": "#78AAC8",
        "h": "#F8FCFF",
        "n": "#303238",
        "e": "#FF641E",
        "E": "#FFC446",
        "f": "#C83210",
    }
    frames = (_ship("E"), _ship("e"), _ship("E"), _ship("."))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("fighter grid must stay 48 by 28")
    failed = [row.replace("e", "r").replace("E", "r").replace("f", "r") for row in frames[0]]
    return palette, [list(frame) for frame in frames], failed
