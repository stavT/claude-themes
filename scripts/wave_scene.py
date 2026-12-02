"""Pixel crest for the Great Wave theme.

An original reading of the public-domain print: a hooked indigo curl, foam
claws along the lip, a little spray, and a tiny Fuji in the hollow. Five to
eight flat colors, with a one-pixel outline. Not a downsample of the scan.
"""

WIDTH, HEIGHT = 48, 36


def _blank():
    return [["."] * WIDTH for _ in range(HEIGHT)]


def _crest(spray: int) -> list[str]:
    import math

    grid = _blank()

    def put(x: int, y: int, color: str) -> None:
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            grid[y][x] = color

    cx, cy = 16, 20
    for y in range(HEIGHT):
        for x in range(WIDTH):
            angle = math.atan2(y - cy, x - cx)
            if angle < 0:
                angle += math.tau
            # Leave the right side open so the curl reads as a hook, not a ring.
            if 0.15 < angle < 1.15:
                continue
            radius = math.hypot(x - cx, y - cy)
            if not 6.5 < radius < 15.5:
                continue
            depth = (radius - 6.5) / 9.0
            if depth > 0.78 and angle > 2.2:
                color = "f"
            elif depth > 0.62 and angle > 2.0:
                color = "w"
            elif depth > 0.42:
                color = "m"
            elif depth > 0.22:
                color = "b"
            else:
                color = "d"
            put(x, y, color)
    for y in range(24, 35):
        for x in range(3, 20):
            if grid[y][x] == ".":
                put(x, y, "b" if (x + y) % 5 else "d")
    for y in (27, 31):
        for x in range(5, 16):
            if grid[y][x] in ("b", "d", "m"):
                put(x, y, "w")
    # Four separated claws. Gaps stay empty so the fingers read in silhouette.
    fingers = (
        ((26, 7), (27, 8), (28, 9), (29, 10), (30, 11), (31, 12), (32, 13)),
        ((32, 5), (33, 6), (34, 7), (35, 8), (36, 9), (37, 10), (38, 11)),
        ((37, 5), (38, 6), (39, 7), (40, 8), (41, 9), (42, 10), (43, 11)),
        ((42, 7), (43, 8), (44, 9), (45, 10), (46, 11), (47, 12)),
    )
    for finger in fingers:
        for x, y in finger:
            put(x, y, "f")
            put(x, y + 1, "w")
        tip_x, tip_y = finger[-1]
        put(tip_x + 1, tip_y + 1, "W")
    for x in range(18, 30):
        put(x, 6, "f")
        put(x, 7, "w")
    spray_dots = ((24, 3), (29, 2), (34, 2), (40, 3), (44, 5), (22, 4), (16, 1))
    for index, (x, y) in enumerate(spray_dots):
        shift = spray if index % 2 == 0 else 0
        put(x + shift, max(0, y - shift), "W")
    for x, y, color in (
        (38, 28, "u"),
        (39, 27, "u"),
        (40, 26, "u"),
        (41, 27, "u"),
        (42, 28, "u"),
        (39, 28, "N"),
        (40, 27, "u"),
        (40, 28, "N"),
        (41, 28, "N"),
    ):
        put(x, y, color)
    outline = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if grid[y][x] not in ("d", "b", "m"):
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or ny < 0 or nx >= WIDTH or ny >= HEIGHT or grid[ny][nx] == ".":
                    outline.append((x, y))
                    break
    for x, y in outline:
        grid[y][x] = "N"
    return ["".join(row) for row in grid]


def wave():
    palette = {
        "N": "#081020",
        "d": "#0E285A",
        "b": "#1A4A92",
        "m": "#3A74B0",
        "w": "#D8C6A4",
        "f": "#F6EEE0",
        "W": "#FCF8EC",
        "u": "#EEF0F2",
    }
    frames = (_crest(0), _crest(1), _crest(0), _crest(1))
    # The third frame tucks one claw tip so the curl is not a static loop.
    tucked = [row for row in frames[2]]
    row = list(tucked[12])
    if len(row) > 45 and row[45] != ".":
        row[45] = "."
        tucked[12] = "".join(row)
    frames = (frames[0], frames[1], tucked, frames[3])
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("wave grid must stay 48 by 36")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
