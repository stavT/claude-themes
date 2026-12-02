"""Original X-wing for the Rebel theme.

Front-quarter view: S-foils open in an X, four engine nacelles, a long nose,
an astromech dome, and red stripes. Drawn in pixels. Not copied from a film
still, a poster, or a game sprite.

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

    def stroke(x0: float, y0: float, x1: float, y1: float, radius: float, color: str) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for step in range(steps + 1):
            blend = step / steps
            cx = x0 + (x1 - x0) * blend
            cy = y0 + (y1 - y0) * blend
            reach = int(radius) + 2
            for y in range(int(cy) - reach, int(cy) + reach + 1):
                for x in range(int(cx) - reach, int(cx) + reach + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= radius * radius:
                        put(x, y, color)

    wings = ((22, 18, 5, 4), (22, 22, 5, 35), (30, 18, 43, 5), (30, 22, 43, 35))
    for x0, y0, x1, y1 in wings:
        stroke(x0, y0, x1, y1, 2.4, "f")
    for x0, y0, x1, y1 in wings:
        stroke(x0 + (x1 - x0) * 0.42, y0 + (y1 - y0) * 0.42, x0 + (x1 - x0) * 0.58, y0 + (y1 - y0) * 0.58, 1.15, "r")
    # Nacelles sit inboard of the wingtips. The tip itself is the cannon.
    for x0, y0, x1, y1 in wings:
        ex = x0 + (x1 - x0) * 0.78
        ey = y0 + (y1 - y0) * 0.78
        stroke(ex, ey, ex, ey, 2.6, "n")
        if glow != ".":
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    if dx * dx + dy * dy <= 2:
                        gx, gy = int(ex) + dx, int(ey) + dy
                        if 0 <= gx < WIDTH and 0 <= gy < HEIGHT:
                            grid[gy][gx] = glow
        tip_x, tip_y = int(x1), int(y1)
        if 0 <= tip_x < WIDTH and 0 <= tip_y < HEIGHT:
            grid[tip_y][tip_x] = "k"
    for y in range(16, 25):
        for x in range(14, 36):
            half = 2 if x < 32 else max(0, (38 - x) // 3)
            if abs(y - 20) <= half:
                put(x, y, "o", force=True)
    for x in range(34, 47):
        half = max(0, (46 - x) // 4)
        for y in range(20 - half, 21 + half):
            put(x, y, "o", force=True)
    put(46, 20, "o", force=True)
    for y in range(17, 21):
        for x in range(27, 33):
            put(x, y, "c", force=True)
    put(29, 18, "h", force=True)
    put(30, 18, "h", force=True)
    for y in range(14, 19):
        for x in range(19, 25):
            if (x - 21) ** 2 + (y - 16) ** 2 <= 6:
                put(x, y, "a", force=True)
    put(21, 15, "h", force=True)
    outline = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if grid[y][x] not in ("o", "f"):
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or ny < 0 or nx >= WIDTH or ny >= HEIGHT or grid[ny][nx] == ".":
                    outline.append((x, y))
                    break
    for x, y in outline:
        if grid[y][x] == "o":
            grid[y][x] = "k"
    return ["".join(row) for row in grid]


def fighter():
    palette = {
        "k": "#1C1614",
        "o": "#C47A40",
        "f": "#B0A48C",
        "r": "#B02828",
        "n": "#3A2A24",
        "e": "#FFB43C",
        "c": "#E8D6AA",
        "h": "#FFF8EC",
        "a": "#D4D8DE",
    }
    frames = (_ship("E"), _ship("e"), _ship("E"), _ship("."))
    palette["E"] = "#FFE28A"
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("fighter grid must stay 48 by 40")
    failed = [row.replace("e", "r").replace("E", "r").replace("o", "R") for row in frames[0]]
    palette["R"] = "#E06B5A"
    return palette, [list(frame) for frame in frames], failed
