"""Original sandworm for the Dune theme.

A thick ringed body rises out of a dune. The head is three peeled-back lip
petals around a dark throat of fine needle teeth, seen in three-quarter view.
Not a still from a film.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
the rights holders of Dune.
"""

import math

WIDTH, HEIGHT = 48, 40


def _worm(lift: int, gust: int) -> list[str]:
    grid = [["."] * WIDTH for _ in range(HEIGHT)]

    def put(x: int, y: int, color: str, force: bool = False) -> None:
        ix, iy = int(x), int(y)
        if 0 <= ix < WIDTH and 0 <= iy < HEIGHT and (force or grid[iy][ix] == "."):
            grid[iy][ix] = color

    def draw_ribbon(points: list[tuple[float, float]], half: int, throat: tuple[float, float]) -> None:
        for index in range(len(points) - 1):
            x0, y0 = points[index]
            x1, y1 = points[index + 1]
            steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for step in range(steps + 1):
                blend = step / steps
                x = x0 + (x1 - x0) * blend
                y = y0 + (y1 - y0) * blend
                dx, dy = x1 - x0, y1 - y0
                length = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / length, dx / length
                # Positive offset faces away from the throat: the sunlit outer skin.
                if nx * (throat[0] - x) + ny * (throat[1] - y) > 0:
                    nx, ny = -nx, -ny
                ring = "s" if (index + step // 2) % 4 < 2 else "d"
                for offset in range(-half, half + 1):
                    if offset >= half - 1:
                        color = "h"
                    elif offset >= 1:
                        color = "m" if ring == "s" else "s"
                    elif offset >= -1:
                        color = ring
                    else:
                        color = "k"
                    put(round(x + nx * offset), round(y + ny * offset), color, force=True)

    # The body is unchanged: a thick ringed curve up out of the dune.
    mouth_x, mouth_y = 33.0, 13.0 - min(lift, 1)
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
                # Leave the throat clear. The petals cover the end of this same curve.
                if (x - mouth_x) ** 2 / 36 + (y - mouth_y) ** 2 / 30 < 1:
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

    throat = (mouth_x, mouth_y)
    # Three petals, far ones first. The near petal is the large lower lip.
    draw_ribbon([(26, mouth_y - 1), (30, mouth_y - 7), (37, mouth_y - 8), (42, mouth_y - 4)], 3, throat)
    draw_ribbon([(24, mouth_y + 3), (20, mouth_y), (21, mouth_y - 5), (26, mouth_y - 6)], 3, throat)
    draw_ribbon([(28, mouth_y + 4), (34, mouth_y + 8), (41, mouth_y + 8), (46, mouth_y + 3)], 4, throat)

    # A triangular throat, not a round disc. Vertices sit between the petals.
    verts = ((mouth_x - 1, mouth_y - 5), (mouth_x - 5, mouth_y + 4), (mouth_x + 6, mouth_y + 3))

    def inside(x: float, y: float) -> bool:
        def side(ax, ay, bx, by) -> float:
            return (x - ax) * (by - ay) - (y - ay) * (bx - ax)

        signs = (
            side(*verts[0], *verts[1]),
            side(*verts[1], *verts[2]),
            side(*verts[2], *verts[0]),
        )
        return all(value <= 0.8 for value in signs) or all(value >= -0.8 for value in signs)

    for y in range(HEIGHT):
        for x in range(WIDTH):
            if inside(x + 0.5, y + 0.5):
                put(x, y, "o", force=True)
    centroid = (
        (verts[0][0] + verts[1][0] + verts[2][0]) / 3,
        (verts[0][1] + verts[1][1] + verts[2][1]) / 3,
    )
    for start, end in ((verts[0], verts[1]), (verts[1], verts[2]), (verts[2], verts[0])):
        for tooth in range(1, 8):
            blend = tooth / 8
            x = start[0] + (end[0] - start[0]) * blend
            y = start[1] + (end[1] - start[1]) * blend
            dx, dy = centroid[0] - x, centroid[1] - y
            length = math.hypot(dx, dy) or 1.0
            ux, uy = dx / length, dy / length
            put(round(x), round(y), "T", force=True)
            put(round(x + ux * 1.7), round(y + uy * 1.7), "T", force=True)

    # Sand pouring off the near petal, plus spray at the dune.
    falls = ((36, mouth_y + 10), (40, mouth_y + 11), (44, mouth_y + 9), (33, mouth_y + 9), (22, mouth_y + 2))
    for index, (x, y) in enumerate(falls):
        shift = gust if index % 2 == 0 else 0
        put(x + shift, y + shift, "n")
        put(x + shift, y + 2, "h")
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
        "T": "#FFF6E4",
        "o": "#120C08",
        "n": "#E0B56A",
    }
    frames = (_worm(0, 0), _worm(1, 1), _worm(0, 2), _worm(1, 0))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("worm grid must stay 48 by 40")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
