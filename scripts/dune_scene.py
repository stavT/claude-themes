"""Sandworm for the Dune theme.

Pixel art provided by the project author: a thick ringed body, a round
mouth of radial teeth, and a burst of sand. The outer background is
transparent.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
the rights holders of Dune.
"""

import math

WIDTH, HEIGHT = 48, 40


def _blank():
    return [["."] * WIDTH for _ in range(HEIGHT)]


def _put(grid, x, y, color, force=False):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < WIDTH and 0 <= y < HEIGHT and (force or grid[y][x] == "."):
        grid[y][x] = color


def _worm(gust: int) -> list[str]:
    grid = _blank()
    for index in range(8):
        progress = index / 7
        cx = 7 + progress * 16
        cy = 32 - progress * 14
        radius = 6.4
        band = "d" if index % 2 == 0 else "s"
        reach = int(radius) + 2
        for y in range(int(cy) - reach, int(cy) + reach + 1):
            for x in range(int(cx) - reach, int(cx) + reach + 1):
                dx, dy = x - cx, y - cy
                if dx * dx + dy * dy > radius * radius:
                    continue
                edge = dx * dx + dy * dy > (radius - 1.4) ** 2
                side = dy * 0.85 - dx * 0.2
                if edge and side < 0:
                    color = "f"
                elif side < -2.2:
                    color = "h"
                elif side > 2.8:
                    color = "k"
                else:
                    color = band
                if index and abs(dx * 0.7 + dy * 0.7) < 0.7 and dx * dx + dy * dy < (radius - 1) ** 2:
                    color = "k"
                _put(grid, x, y, color, force=True)
    mouth_x, mouth_y = 34, 11
    for y in range(HEIGHT):
        for x in range(WIDTH):
            dist = math.hypot(x - mouth_x, y - mouth_y)
            if dist <= 10.2:
                if dist > 8.6:
                    color = "f"
                elif dist > 6.6:
                    color = "s"
                else:
                    color = "o"
                _put(grid, x, y, color, force=True)
    for tooth in range(18):
        angle = tooth / 18 * math.tau
        for radius, color in ((5.2, "T"), (6.4, "h"), (7.2, "T")):
            _put(grid, mouth_x + math.cos(angle) * radius, mouth_y + math.sin(angle) * radius, color, force=True)
    for y, span in ((33, 8), (34, 12), (35, 16), (36, 18), (37, 16), (38, 12), (39, 8)):
        for x in range(4, 4 + span):
            if grid[y][x] == "." and (x * 3 + y * 5) % 7 != 0:
                _put(grid, x, y, "h" if (x * 3 + y) % 7 < 3 else "n")
    grains = ((8, 30), (12, 28), (16, 27), (20, 26), (24, 29), (28, 24), (32, 22), (6, 32), (18, 31), (22, 33))
    for index, (x, y) in enumerate(grains):
        shift = gust if index % 2 == 0 else 0
        lift = gust if index % 3 == 0 else 0
        _put(grid, x + shift, y - lift, "f")
    return ["".join(row) for row in grid]


def worm():
    palette = {
        "k": "#301A0C",
        "d": "#6E3E1C",
        "s": "#A86430",
        "h": "#DCA460",
        "f": "#F0C878",
        "n": "#BE8C46",
        "T": "#FFECC8",
        "o": "#100806",
    }
    frames = (_worm(0), _worm(1), _worm(2), _worm(1))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("worm grid must stay 48 by 40")
    if frames[0] == frames[2]:
        raise RuntimeError("worm frames do not move")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
