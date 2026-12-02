"""Original starfighter for the Rebel theme.

This is not a still from a film. The foils open across the four frames.
Nose to the right. o hull, f foil, c cockpit, e engine, r the failed hull.
"""


def _blank():
    return [["."] * 28 for _ in range(12)]


def _paint(foils: str, engine: bool, failed: bool) -> list[str]:
    grid = _blank()

    def hline(y: int, start: int, stop: int, char: str) -> None:
        for x in range(start, stop):
            grid[y][x] = char

    hull = "r" if failed else "o"
    for y in range(4, 8):
        hline(y, 8, 22, "e" if engine and y in (5, 6) else hull)
    hline(5, 22, 26, hull)
    hline(6, 22, 27, hull)
    if not failed:
        grid[5][9] = "c"
        grid[5][10] = "c"
        grid[6][9] = "c"
    if foils == "closed":
        for y in (4, 7):
            hline(y, 6, 20, "f")
    elif foils == "half":
        for y in (3, 8):
            hline(y, 8, 18, "f")
        for y in (2, 9):
            hline(y, 10, 16, "f")
    else:
        for y, start, stop in ((1, 10, 16), (2, 10, 16), (3, 8, 18), (8, 8, 18), (9, 10, 16), (10, 10, 16)):
            hline(y, start, stop, "f")
        for y in (4, 7):
            hline(y, 10, 16, "f")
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
        _paint("open", False, False),
        _paint("half", False, False),
        _paint("open", True, False),
    )
    for frame in frames:
        if len(frame) != 12 or any(len(row) != 28 for row in frame):
            raise RuntimeError("fighter grid must stay 28 by 12")
    return palette, [list(frame) for frame in frames], _paint("closed", False, True)
