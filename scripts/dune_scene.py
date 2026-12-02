"""Original sandworm for the Dune theme.

A thick ringed body, as wide as the mouth, curves up out of a dune. The
mouth is a tilted opening: a dark lip, pink flesh, and two rings of pale
teeth around an uneven throat. Not a still from a film.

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

    mouth_x, mouth_y = 30.0, 14.0 - min(lift, 1)
    # The opening is an ellipse, tilted so it reads as the end of the body.
    tilt = -0.42
    rx, ry = 11.0, 8.4
    cosine, sine = math.cos(tilt), math.sin(tilt)

    def mouth_norm(x: int, y: int) -> tuple[float, float, float]:
        dx, dy = x + 0.5 - mouth_x, y + 0.5 - mouth_y
        # Inverse of the tilt, then compare with the ellipse radii.
        lx = dx * cosine + dy * sine
        ly = -dx * sine + dy * cosine
        return math.hypot(lx / rx, ly / ry), math.atan2(ly, lx), lx

    def point_on(angle: float, scale: float) -> tuple[float, float]:
        ex = math.cos(angle) * rx * scale
        ey = math.sin(angle) * ry * scale
        return mouth_x + ex * cosine - ey * sine, mouth_y + ex * sine + ey * cosine

    def stamp_tooth(angle: float, scale: float, color: str) -> None:
        """Base is two pixels, the point is one pixel, three pixels inward."""
        bx, by = point_on(angle, scale)
        cx, cy = point_on(angle, 0.0)
        span = math.hypot(cx - bx, cy - by) or 1.0
        ux, uy = (cx - bx) / span, (cy - by) / span
        px, py = -uy, ux
        put(int(round(bx)), int(round(by)), color, force=True)
        put(int(round(bx + px)), int(round(by + py)), color, force=True)
        put(int(round(bx + ux * 1.5)), int(round(by + uy * 1.5)), color, force=True)
        put(int(round(bx + ux * 2.8)), int(round(by + uy * 2.8)), color, force=True)

    # Mouth diameter is about 22. The body stays about two thirds of that.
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
                if mouth_norm(x, y)[0] < 1.2:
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
            scale, angle, across = mouth_norm(x, y)
            if scale > 1.02:
                continue
            dx, dy = x + 0.5 - mouth_x, y + 0.5 - mouth_y
            lx = dx * cosine + dy * sine
            ly = -dx * sine + dy * cosine
            # Offset blobs, so the opening is a lumpy hole rather than a pupil.
            blobs = ((1.8, -0.6, 2.7), (-2.1, 0.5, 2.5), (0.4, 1.9, 2.1), (-0.3, -1.7, 1.6))
            in_throat = any((lx - bx) ** 2 + (ly - by) ** 2 < radius * radius for bx, by, radius in blobs)
            if scale > 0.78:
                color = "p"
            elif in_throat:
                color = "o"
            elif across < 0.2:
                color = "F"
            else:
                color = "f"
            put(x, y, color, force=True)
    # Teeth go on last. Sixteen around the flesh, ten shorter ones in the hole.
    for tooth in range(16):
        stamp_tooth((tooth + 0.5) / 16 * math.tau - math.pi, 0.62, "T")
    for tooth in range(10):
        stamp_tooth((tooth + 0.5) / 10 * math.tau - math.pi + 0.2, 0.34, "t")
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
        "p": "#3A1014",
        "f": "#C04858",
        "F": "#F09088",
        "t": "#FFE0C8",
        "T": "#FFF8F2",
        "o": "#14080C",
        "n": "#E0B56A",
    }
    frames = (_worm(0, 0), _worm(1, 1), _worm(0, 2), _worm(1, 0))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("worm grid must stay 48 by 40")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
