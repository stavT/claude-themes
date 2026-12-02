"""Top-down quadcopter for the Drone theme.

An original X-frame with four rotors. The blades step around the rotor
and a nav light blinks. Not traced from a photograph.
"""


def _quad(step: int, led: bool) -> list[str]:
    grid = [["."] * 22 for _ in range(22)]

    def put(x: int, y: int, char: str) -> None:
        if 0 <= x < 22 and 0 <= y < 22 and grid[y][x] == ".":
            grid[y][x] = char

    for i in range(3, 19):
        grid[i][i] = "a"
        grid[21 - i][i] = "a"
    for y in range(8, 14):
        for x in range(8, 14):
            grid[y][x] = "b"
    blades = (
        [(-2, 0), (-1, 0), (1, 0), (2, 0)],
        [(0, -2), (0, -1), (0, 1), (0, 2)],
        [(-2, -1), (-1, 0), (1, 0), (2, 1)],
        [(-1, -2), (0, -1), (0, 1), (1, 2)],
    )
    for cx, cy in ((4, 4), (17, 4), (4, 17), (17, 17)):
        for dx, dy in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1), (0, 0)):
            put(cx + dx, cy + dy, "r")
        for dx, dy in blades[step % 4]:
            grid[cy + dy][cx + dx] = "c"
    if led:
        grid[6][17] = "l"
    return ["".join(row) for row in grid]


def quadcopter():
    palette = {
        "a": "#6E8A96",
        "b": "#1E3A44",
        "r": "#163038",
        "c": "#9FCFD4",
        "l": "#3EE0D0",
    }
    frames = (_quad(0, True), _quad(1, False), _quad(2, True), _quad(3, False))
    for frame in frames:
        if len(frame) != 22 or any(len(row) != 22 for row in frame):
            raise RuntimeError("quad grid must stay 22 by 22")
    return palette, [list(frame) for frame in frames], _quad(0, False)
