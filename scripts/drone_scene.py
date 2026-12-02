"""Quadcopter for the Drone theme.

Pixel art provided by the project author: an olive hull, four rotors,
orange lights, and a star insignia. The outer background is transparent.
"""


WIDTH, HEIGHT = 46, 22


def _blank():
    return [["."] * WIDTH for _ in range(HEIGHT)]


def _put(grid, x, y, color, force=False):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < WIDTH and 0 <= y < HEIGHT and (force or grid[y][x] == "."):
        grid[y][x] = color


def _quad(step: int, led: bool) -> list[str]:
    grid = _blank()
    for y in (6, 15):
        for x in range(8, 38):
            _put(grid, x, y, "d")
            _put(grid, x, y - 1, "o")
    for y in range(7, 16):
        inset = 0 if 9 <= y <= 13 else 1
        for x in range(14 + inset, 33 - inset):
            _put(grid, x, y, "o", force=True)
    for y in range(8, 14):
        for x in range(16, 25):
            _put(grid, x, y, "c", force=True)
    for x in range(17, 23):
        _put(grid, x, 9, "n", force=True)
    star = ("..s..", "s.s.s", "sssss", ".s.s.", "..s..")
    for dy, row in enumerate(star):
        for dx, ch in enumerate(row):
            if ch == "s":
                _put(grid, 26 + dx, 9 + dy, "s", force=True)
    for index, (x, y) in enumerate(((11, 6), (11, 15), (34, 6), (34, 15))):
        if led:
            color = "l"
        elif index == 0:
            color = "d"
        else:
            color = "r"
        _put(grid, x, y, color, force=True)
        _put(grid, x + 1, y, "r" if led or index else "d", force=True)
    blades = (
        ((-3, 0), (-2, 0), (-1, 0), (1, 0), (2, 0), (3, 0)),
        ((0, -2), (0, -1), (0, 1), (0, 2), (-1, 0), (1, 0)),
        ((-2, -1), (-1, -1), (1, 1), (2, 1), (-2, 1), (2, -1)),
        ((-2, 1), (-1, 0), (1, 0), (2, -1), (0, -2), (0, 2)),
    )
    for cx, cy in ((6, 4), (6, 17), (39, 4), (39, 17)):
        for dx, dy in ((-1, 0), (1, 0), (0, 0), (0, -1), (0, 1)):
            _put(grid, cx + dx, cy + dy, "n", force=True)
        for dx, dy in blades[step % 4]:
            _put(grid, cx + dx, cy + dy, "g", force=True)
        _put(grid, cx, cy, "k", force=True)
    for x in range(21, 26):
        _put(grid, x, 16, "d", force=True)
    _put(grid, 23, 17, "k", force=True)
    _put(grid, 23, 18, "n", force=True)
    _put(grid, 22, 18, "r", force=True)
    return ["".join(row) for row in grid]


def quadcopter():
    palette = {
        "k": "#161812",
        "d": "#3E4634",
        "o": "#626A4E",
        "n": "#242A22",
        "c": "#182018",
        "g": "#969892",
        "r": "#E07028",
        "l": "#F08C30",
        "s": "#F4F4EC",
    }
    frames = (_quad(0, True), _quad(1, False), _quad(2, True), _quad(3, False))
    for frame in frames:
        if len(frame) != HEIGHT or any(len(row) != WIDTH for row in frame):
            raise RuntimeError("quad grid must stay 46 by 22")
    return palette, [list(frame) for frame in frames], _quad(0, False)
