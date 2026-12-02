"""Original starfighter for the Rebel theme.

This is not a still from a film. The foils open across the four frames.
Nose to the right. o hull, f foil, c cockpit, e engine, r the failed hull.
"""


def _blank():
    return [["."] * 28 for _ in range(16)]


def _paint(foils: str, engine: bool, failed: bool) -> list[str]:
    grid = _blank()

    def hline(y: int, start: int, stop: int, char: str) -> None:
        for x in range(start, stop):
            grid[y][x] = char

    hull = "r" if failed else "o"
    # Nose to the right, engines at the rear, foils above and below the hull.
    for y in range(6, 10):
        hline(y, 6, 24, hull)
    hline(7, 24, 27, hull)
    hline(8, 24, 27, hull)
    if not failed:
        grid[7][20] = "c"
        grid[7][21] = "c"
        grid[8][20] = "c"
    if foils == "closed":
        hline(5, 8, 20, "f")
        hline(10, 8, 20, "f")
    elif foils == "half":
        hline(3, 10, 18, "f")
        hline(4, 9, 18, "f")
        hline(11, 9, 18, "f")
        hline(12, 10, 18, "f")
    else:
        hline(1, 12, 18, "f")
        hline(2, 11, 18, "f")
        hline(3, 10, 17, "f")
        hline(4, 9, 16, "f")
        hline(11, 9, 16, "f")
        hline(12, 10, 17, "f")
        hline(13, 11, 18, "f")
        hline(14, 12, 18, "f")
    if engine:
        for y in (6, 7, 8, 9):
            hline(y, 2, 6, "e")
    return ["".join(row) for row in grid]


def fighter():
    palette = {
        "o": "#E07A3D",
        "f": "#C4B49A",
        "c": "#F0E6D2",
        "e": "#E6C36A",
        "r": "#E06B5A",
    }
    frames = (
        _paint("closed", False, False),
        _paint("open", True, False),
        _paint("half", True, False),
        _paint("open", False, False),
    )
    for frame in frames:
        if len(frame) != 16 or any(len(row) != 28 for row in frame):
            raise RuntimeError("fighter grid must stay 28 by 16")
    return palette, [list(frame) for frame in frames], _paint("closed", False, True)
