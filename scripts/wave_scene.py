"""Pixel crest for the Great Wave theme.

An original reading of the public-domain print: a tall indigo curl, leaning
forward, with cream claws on the lip and a tiny Fuji on the water. Not a
downsample of the scan.
"""

import math

WIDTH, HEIGHT = 48, 36


def _blank():
    return [["."] * WIDTH for _ in range(HEIGHT)]


def _crest(lift: int, tuck: bool) -> list[str]:
    grid = _blank()

    def put(x: int, y: int, color: str, force: bool = False) -> None:
        if 0 <= x < WIDTH and 0 <= y < HEIGHT and (force or grid[y][x] == "."):
            grid[y][x] = color

    # A tall hook. The lip leans forward (right) and stays open underneath.
    samples = []
    for index in range(52):
        progress = index / 51
        angle = 2.30 + progress * 3.62
        x = 14 + math.cos(angle) * 8.2 + progress * 8
        y = 16.5 + math.sin(angle) * 15.2
        samples.append((x, y, progress))

    def stamp(x: float, y: float, nx: float, ny: float, progress: float) -> None:
        # Positive offset is the outside of the curl. Negative is the hollow.
        for offset in range(-4, 5):
            px = int(round(x + nx * offset))
            py = int(round(y + ny * offset))
            if offset <= -3:
                color = "N"
            elif offset <= -1:
                color = "d"
            elif offset == 0:
                color = "b"
            elif offset == 1:
                color = "m"
            else:
                color = "m"
            # Thin cream streaks follow the curve, inside the blue.
            if offset in (0, 1) and int(progress * 14) % 3 == 0:
                color = "w"
            # The breaking lip is cream.
            if progress > 0.60 and offset >= 3:
                color = "f"
            put(px, py, color, force=True)

    for index, (x, y, progress) in enumerate(samples):
        if index == 0:
            tx, ty = samples[1][0] - x, samples[1][1] - y
        elif index == len(samples) - 1:
            tx, ty = x - samples[index - 1][0], y - samples[index - 1][1]
        else:
            tx = samples[index + 1][0] - samples[index - 1][0]
            ty = samples[index + 1][1] - samples[index - 1][1]
        length = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / length, tx / length
        # Point the positive normal outward, away from the hollow.
        if nx * (x - 20) + ny * (y - 16) < 0:
            nx, ny = -nx, -ny
        stamp(x, y, nx, ny, progress)

    # Six separate claws. Each is three pixels, hooked down off the lip.
    for claw in range(6):
        progress = 0.62 + claw * 0.065
        index = min(len(samples) - 1, int(progress * (len(samples) - 1)))
        x, y, _ = samples[index]
        prev = samples[max(0, index - 1)]
        tx, ty = x - prev[0], y - prev[1]
        length = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / length, tx / length
        if ny < 0:
            nx, ny = -nx, -ny
        steps = 3 if not (tuck and claw == 5) else 2
        for step in range(steps):
            px = int(round(x + nx * (4.2 + step) + step * 0.8))
            py = int(round(y + ny * (4.2 + step) + step * 0.35 + (lift if step == steps - 1 else 0)))
            put(px, py, "W" if step == steps - 1 else "f", force=True)

    # The lifted frame carries the crest's foam onto the top row.
    if lift:
        tops = [x for x in range(WIDTH) if grid[1][x] in ("W", "f", "w")]
        for x in tops:
            put(x, 0, "W", force=True)
        if not tops:
            put(18, 0, "W", force=True)
            put(18, 1, "f", force=True)

    for y in range(32, HEIGHT):
        for x in range(3, 42):
            if grid[y][x] == ".":
                put(x, y, "b" if y == 32 and x % 5 == 0 else "d")
    # Fuji sits on that water line, inside the wave, white cap on a small cone.
    for y in range(28, 34):
        half = y - 28
        for x in range(27 - half, 28 + half):
            put(x, y, "u" if y <= 29 else "m", force=True)
    return ["".join(row) for row in grid]


def wave():
    palette = {
        "N": "#081028",
        "d": "#0E2858",
        "b": "#1A4C96",
        "m": "#3A78B8",
        "w": "#D8C6A4",
        "f": "#F4EBDA",
        "W": "#FFF8EC",
        "u": "#F4F7FB",
    }
    frames = (_crest(0, False), _crest(1, False), _crest(0, True), _crest(1, True))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("wave grid must stay 48 by 36")
    return palette, [list(frame) for frame in frames], [row for row in frames[0]]
