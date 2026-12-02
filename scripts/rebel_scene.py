"""Original X-wing for the Rebel theme.

Side and rear three-quarter view, nose to the right. A thick wedge hull,
a glass canopy, an astromech dome, and S-foils as thick plates opening
toward the engines. Drawn in pixels. Not copied from a film still or a
game sprite.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
Lucasfilm or Disney.
"""

WIDTH, HEIGHT = 48, 40


def _blank():
    return [["."] * WIDTH for _ in range(HEIGHT)]


def _ship(glow: str) -> list[str]:
    grid = _blank()

    def put(x: int, y: int, color: str, force: bool = False) -> None:
        if 0 <= x < WIDTH and 0 <= y < HEIGHT and (force or grid[y][x] == "."):
            grid[y][x] = color

    def plate(x0: float, y0: float, x1: float, y1: float, thick: float) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
        dx, dy = x1 - x0, y1 - y0
        length = max((dx * dx + dy * dy) ** 0.5, 0.001)
        px, py = -dy / length, dx / length
        for step in range(steps + 1):
            blend = step / steps
            cx = x0 + dx * blend
            cy = y0 + dy * blend
            span = int(thick) + 2
            for offset in range(-span, span + 1):
                if abs(offset) > thick:
                    continue
                x = int(round(cx + px * offset))
                y = int(round(cy + py * offset))
                # The sunlit edge of each plate is the side toward the top of the sprite.
                if offset < -0.6:
                    color = "g"
                elif offset > 0.8:
                    color = "u"
                else:
                    color = "m"
                put(x, y, color, force=True)

    # Two pairs, opening to the left. A gap between the pairs keeps them from becoming one wedge.
    plate(18, 16, 6, 5, 2.0)
    plate(20, 18, 4, 11, 2.0)
    plate(20, 22, 4, 29, 2.0)
    plate(18, 24, 6, 35, 2.0)
    # Thick through the cockpit, then a short point. Six pixels tall at the rear.
    for x in range(12, 47):
        if x < 36:
            half = 2.6
        else:
            half = 2.6 * (46 - x) / 10
        for y in range(HEIGHT):
            delta = y - 20
            if abs(delta) > half + 0.35:
                continue
            if delta < -1:
                color = "g"
            elif delta > 1:
                color = "u"
            else:
                color = "m"
            put(x, y, color, force=True)
    put(46, 20, "g", force=True)
    for mark in (18, 24, 31):
        for y in range(18, 23):
            if grid[y][mark] in ("g", "m", "u"):
                grid[y][mark] = "r"
    for y in range(16, 21):
        for x in range(34, 40):
            if (x - 37) ** 2 + (y - 18) ** 2 <= 7:
                put(x, y, "c", force=True)
    put(36, 17, "h", force=True)
    for y in range(15, 21):
        for x in range(27, 33):
            if (x - 29) ** 2 + (y - 18) ** 2 <= 7:
                put(x, y, "a", force=True)
    for x in range(27, 32):
        put(x, 18, "b", force=True)
    put(29, 16, "h", force=True)
    for cx, cy in ((5, 8), (3, 14), (3, 26), (5, 32)):
        for y in range(cy - 3, cy + 4):
            for x in range(cx - 3, cx + 4):
                if (x - cx) ** 2 + (y - cy) ** 2 <= 4.5:
                    put(x, y, "n", force=True)
        if glow != ".":
            put(cx - 2, cy, glow, force=True)
            put(cx - 1, cy, glow, force=True)
            put(cx - 2, cy - 1, glow, force=True)
    return ["".join(row) for row in grid]


def fighter():
    palette = {
        "g": "#E4E8EE",
        "m": "#B4BCC8",
        "u": "#5E6874",
        "k": "#1A1E24",
        "r": "#C42828",
        "c": "#1A3044",
        "h": "#F4FBFF",
        "a": "#E6EEF6",
        "b": "#6AA4D0",
        "n": "#2C3238",
        "e": "#FF5A1E",
        "E": "#FFC46A",
        "R": "#E06B5A",
    }
    frames = (_ship("E"), _ship("e"), _ship("E"), _ship("."))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("fighter grid must stay 48 by 40")
    failed = [row.replace("e", "r").replace("E", "r").replace("g", "R") for row in frames[0]]
    return palette, [list(frame) for frame in frames], failed
