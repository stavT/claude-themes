"""Original sandworm for the Dune theme.

A segmented body and an open mouth. Not a still from a film.
s is the hide, and the mouth is a gap in the head.
"""


def _worm(lift: int, tuck: int = 0) -> list[str]:
    """A taper from the tail on the left to an open mouth on the right."""
    grid = [["."] * 28 for _ in range(14)]
    for x in range(2 + tuck, 26):
        thickness = 1 + (x - 2) // 5
        if x > 21:
            thickness = 3
        center = 7 - lift
        for dy in range(-thickness, thickness + 1):
            y = center + dy
            if 0 <= y < 14:
                grid[y][x] = "s"
        if 22 <= x <= 24:
            for dy in (-1, 0):
                y = center + dy
                if 0 <= y < 14:
                    grid[y][x] = "."
    return ["".join(row) for row in grid]


def worm():
    palette = {"s": "#C4924A"}
    sunk = _worm(0)
    frames = (_worm(0), _worm(1), _worm(2), _worm(1, tuck=3))
    for frame in frames:
        if len(frame) != 14 or any(len(row) != 28 for row in frame):
            raise RuntimeError("worm grid must stay 28 by 14")
    return palette, [list(frame) for frame in frames], [row for row in sunk]
