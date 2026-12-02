"""Original sandworm for the Dune theme.

A ringed body rises in an arc out of a dune. The mouth faces the viewer:
a dark throat, a ring of crystal teeth, and sand at the base. Not a still
from a film.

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

    points = []
    for index in range(26):
        progress = index / 25
        px = 8 + progress * 16
        py = 35 - lift - (progress ** 1.35) * 20
        points.append((px, py, index))
    for px, py, index in points:
        radius = 3.1 + index / 22
        band = "d" if (index // 3) % 2 == 0 else "s"
        for y in range(int(py - radius) - 1, int(py + radius) + 2):
            for x in range(int(px - radius) - 1, int(px + radius) + 2):
                if (x - px) ** 2 + (y - py) ** 2 > radius * radius:
                    continue
                along = (x - px) + (y - py)
                if along < -radius * 0.45:
                    color = "h"
                elif along < 0:
                    color = "m"
                else:
                    color = band
                put(x, y, color, force=True)
    mouth_x, mouth_y = 32, 13 - min(lift, 1)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            distance = math.hypot(x - mouth_x, y - mouth_y)
            if 8.6 < distance <= 11.4:
                put(x, y, "s", force=True)
            elif distance <= 5.6:
                # Open throat. Transparent, so the silhouette shows the mouth.
                grid[y][x] = "."
    for tooth in range(12):
        angle = tooth / 12 * math.tau + 0.15
        # A crystal tooth: two pixels on the rim and one reaching into the throat.
        for radius, color in ((8.2, "t"), (7.3, "T"), (6.4, "T")):
            put(int(mouth_x + math.cos(angle) * radius), int(mouth_y + math.sin(angle) * radius), color, force=True)
    spray = ((10, 33), (12, 34), (15, 32), (8, 35), (18, 34), (14, 36), (11, 31), (20, 35))
    for index, (x, y) in enumerate(spray):
        put(x + (gust if index % 2 == 0 else 0), y, "n")
    for y in range(36, HEIGHT):
        for x in range(0, 26):
            if grid[y][x] == "." and (y > 37 or x < 20):
                put(x, y, "n" if (x + y) % 3 else "d")
    return ["".join(row) for row in grid]


def worm():
    palette = {
        "d": "#7A4A20",
        "s": "#C4924A",
        "m": "#E0B06A",
        "h": "#F0D2A0",
        "t": "#F4E6C8",
        "T": "#FFF6E4",
        "n": "#D4A45C",
    }
    frames = (_worm(0, 0), _worm(1, 1), _worm(2, 0), _worm(1, 2))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("worm grid must stay 48 by 40")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
