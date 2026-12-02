"""Original sandworm for the Dune theme.

A segmented body and an open mouth. Not a still from a film.
s is the hide, and the mouth is a gap in the head.
"""


def _worm(lift: int, tuck: int = 0) -> list[str]:
    """A curving segmented body with a round mouth facing the side."""
    grid = [["."] * 28 for _ in range(16)]
    for x in range(1, 18):
        if tuck and x < 1 + tuck:
            continue
        progress = (x - 1) / 16
        center = 13 - int(7 * progress * progress) - min(lift, 2)
        thick = 1 if x < 5 else 2
        color = "d" if (x // 3) % 2 == 0 else "s"
        for dy in range(-thick, thick + 1):
            y = center + dy
            if 0 <= y < 16:
                grid[y][x] = color
    head_x, head_y = 22, 5 - min(lift, 2)
    for y in range(16):
        for x in range(28):
            distance = ((x - head_x) ** 2 + (y - head_y) ** 2) ** 0.5
            if 3.1 < distance <= 5.1:
                grid[y][x] = "s"
    for ox, oy in ((4, 0), (3, -2), (3, 2), (1, -4), (1, 4), (0, -5), (0, 5), (-2, -4), (-2, 4)):
        x, y = head_x + ox, head_y + oy
        if 0 <= x < 28 and 0 <= y < 16:
            grid[y][x] = "t"
    return ["".join(row) for row in grid]


def worm():
    palette = {"s": "#C4924A", "d": "#7A4E20", "t": "#F0E2C4"}
    sunk = _worm(0)
    frames = (_worm(0), _worm(1), _worm(2), _worm(1, tuck=3))
    for frame in frames:
        if len(frame) != 16 or any(len(row) != 28 for row in frame):
            raise RuntimeError("worm grid must stay 28 by 16")
    return palette, [list(frame) for frame in frames], [row for row in sunk]
