"""Original sandworm for the Dune theme.

A thick ringed body, as wide as the mouth, curves up out of a dune. The
mouth faces the viewer: a fleshy rim, a dense ring of crystal teeth, and
a dark throat. Not a still from a film.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
the rights holders of Dune.
"""

import math

WIDTH, HEIGHT = 48, 40


def _worm(lift: int, gust: int) -> list[str]:
    grid = [["."] * WIDTH for _ in range(HEIGHT)]

    def put(x: int, y: int, color: str, force: bool = False) -> None:
        if 0 <= x < WIDTH and 0 <= y < HEIGHT and (force or grid[y][x] == "."):
            grid[y][x] = color

    mouth_x, mouth_y = 30, 14 - min(lift, 1)
    # Mouth diameter is 20. The body stays about two thirds of that.
    points = []
    for index in range(18):
        progress = index / 17
        px = 8 + progress * 14
        py = 33 - (progress ** 1.2) * 14
        points.append((px, py, index))
    for px, py, index in points:
        radius = 6.6
        band = "d" if (index // 3) % 2 == 0 else "s"
        for y in range(int(py - radius) - 1, int(py + radius) + 2):
            for x in range(int(px - radius) - 1, int(px + radius) + 2):
                if (x - px) ** 2 + (y - py) ** 2 > radius * radius:
                    continue
                if (x - mouth_x) ** 2 + (y - mouth_y) ** 2 < 9 * 9:
                    continue
                side = (x - px) * 0.65 + (y - py)
                if side < -2.4:
                    color = "h"
                elif side < 0:
                    color = "m" if band == "s" else "s"
                elif side > 2.6:
                    color = "k"
                else:
                    color = band
                put(x, y, color, force=True)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            distance = math.hypot(x - mouth_x, y - mouth_y)
            if distance <= 11:
                if distance > 9.2:
                    put(x, y, "k", force=True)
                elif distance > 7.4:
                    put(x, y, "s", force=True)
                elif distance > 5.2:
                    put(x, y, "t", force=True)
                else:
                    put(x, y, "o", force=True)
    for tooth in range(16):
        angle = tooth / 16 * math.tau
        for radius in (5.4, 4.5, 3.8):
            put(
                int(round(mouth_x + math.cos(angle) * radius)),
                int(round(mouth_y + math.sin(angle) * radius)),
                "T",
                force=True,
            )
        for side in (-0.12, 0.12):
            put(
                int(round(mouth_x + math.cos(angle + side) * 5.6)),
                int(round(mouth_y + math.sin(angle + side) * 5.6)),
                "t",
                force=True,
            )
    for tooth in range(6):
        angle = tooth / 6 * math.tau + 0.35
        put(
            int(round(mouth_x + math.cos(angle) * 2.4)),
            int(round(mouth_y + math.sin(angle) * 2.4)),
            "i",
            force=True,
        )
    spray = ((9, 32), (12, 33), (6, 34), (15, 31), (18, 33), (11, 30), (16, 35), (8, 36))
    for index, (x, y) in enumerate(spray):
        put(x + (gust if index % 2 == 0 else 0), y - (gust if index % 3 == 0 else 0), "n")
    for y in range(35, HEIGHT):
        for x in range(0, 28):
            ridge = int(2 * math.sin(x * 0.45))
            if y + ridge >= 36 and grid[y][x] == ".":
                put(x, y, "h" if (x + y) % 5 == 0 else "n")
    return ["".join(row) for row in grid]


def worm():
    palette = {
        "k": "#3A2414",
        "d": "#6A3C1C",
        "s": "#C4843C",
        "m": "#E0A85C",
        "h": "#F2D09A",
        "t": "#F4E4C4",
        "T": "#FFF8EC",
        "i": "#A89878",
        "o": "#140C08",
        "n": "#E0B56A",
    }
    frames = (_worm(0, 0), _worm(1, 1), _worm(0, 2), _worm(1, 0))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("worm grid must stay 48 by 40")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
