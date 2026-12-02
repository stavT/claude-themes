#!/usr/bin/env python3
"""Spock art.

The mascot is pixel art provided by the project author: Spock holding a
tricorder. The viewscreen scene below is a separate bridge plate and is
not the mascot.
"""

import math

W, H = 80, 36
FRAMES = 12

BAYER = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)

# Dark to light, hand-picked. Dither only sits on the boundary between two of these.
SKY = ("space", "navy", "nebula", "haze", "dust")

COLORS = {
    "void": "#070B16",
    "space": "#0C1428",
    "navy": "#1A2E58",
    "nebula": "#3A4E86",
    "haze": "#6E628C",
    "dust": "#8E7A9A",
    "dim": "#5C6C88",
    "star": "#C9D7EE",
    "hot": "#F7FBFF",
    "glow": "#8AA4C8",
    "ink": "#04060C",
    "rim": "#8EC4E4",
    "frame": "#24344E",
    "rivet": "#8AA0B8",
    "console": "#101828",
    "panel": "#1C2A40",
    "spill": "#1E3A5C",
    "lamp": "#7EB6D9",
    "gold": "#C4A574",
    "amber": "#E6C36A",
    "screen": "#123044",
    "trace": "#8FD0D0",
    "metal": "#C5D0DC",
    "shade": "#6E7C8C",
    "shine": "#F2F6FA",
    "engine": "#F4E2A0",
    "planet": "#6A5878",
    "lit": "#C4B0C8",
    "shadow": "#2A2038",
    "alarm": "#E06B6B",
}


class Canvas:
    def __init__(self):
        self.px = [["void"] * W for _ in range(H)]

    def put(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H and color is not None:
            self.px[y][x] = color

    def rect(self, x, y, w, h, color):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.put(xx, yy, color)

    def frame(self, x, y, w, h, color):
        self.rect(x, y, w, 1, color)
        self.rect(x, y + h - 1, w, 1, color)
        self.rect(x, y, 1, h, color)
        self.rect(x + w - 1, y, 1, h, color)

    def rows(self):
        order = list(COLORS)
        letter = {name: "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, name in enumerate(order)}
        return ["".join(letter[self.px[y][x]] for x in range(W)) for y in range(H)]


def _sky_name(x, y, frame):
    drift = frame * 0.85
    value = (
        0.52
        + 0.34 * math.sin((x + drift) / 10.0)
        + 0.20 * math.sin((y * 1.4 - drift * 0.35) / 6.0)
        + 0.16 * math.sin((x * 0.35 + y + drift) / 8.0)
    )
    edges = (0.28, 0.48, 0.68, 0.90, 1.15)
    index = 0
    for step, edge in enumerate(edges):
        if value >= edge:
            index = step
    index = min(index, len(SKY) - 1)
    if index < len(SKY) - 1 and abs(value - edges[index]) < 0.045 and BAYER[y % 4][x % 4] < 5:
        return SKY[index + 1]
    return SKY[index]


def _window(canvas, frame):
    for y in range(2, 27):
        for x in range(2, W - 2):
            canvas.put(x, y, _sky_name(x, y, frame))
    _planet(canvas)
    _stars(canvas, frame)
    _ship(canvas, frame)
    canvas.frame(1, 1, W - 2, 27, "ink")
    canvas.frame(2, 2, W - 4, 25, "rim")
    canvas.frame(3, 3, W - 6, 23, "frame")
    for rx in (4, W - 5):
        for ry in (3, 25):
            canvas.put(rx, ry, "rivet")


def _planet(canvas):
    cx, cy, rx, ry = 18, 9, 7, 5
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny > 1:
                continue
            if nx > 0.62:
                color = "lit"
            elif nx > 0.35:
                color = "shine"
            elif nx < -0.25:
                color = "shadow"
            else:
                color = "planet"
            canvas.put(x, y, color)
    canvas.put(cx + rx, cy, "lit")
    canvas.put(cx + rx - 1, cy - 1, "shine")


def _stars(canvas, frame):
    for index in range(28):
        x = 6 + (index * 19) % (W - 12)
        y = 5 + (index * 7) % 18
        if canvas.px[y][x] in {"planet", "shadow", "lit", "shine"}:
            continue
        kind = index % 5
        phase = (index + frame) % 4
        if phase == 0:
            continue
        if kind == 0:
            canvas.put(x, y, "hot")
            canvas.put(x - 1, y, "star")
            canvas.put(x + 1, y, "star")
            canvas.put(x, y - 1, "star")
            canvas.put(x, y + 1, "star")
            canvas.put(x - 1, y - 1, "glow")
            canvas.put(x + 1, y + 1, "glow")
        elif kind == 1:
            canvas.put(x, y, "hot" if phase == 1 else "star")
        else:
            canvas.put(x, y, "star" if phase > 1 else "dim")


def _ship(canvas, frame):
    """Saucer, neck, and two nacelles. Original silhouette, not a portrait."""
    x = 6 + frame * 4
    y = 14
    # Saucer outline, then a three-tone fill and a row of windows.
    canvas.rect(x + 6, y, 12, 1, "ink")
    canvas.rect(x + 3, y + 1, 18, 1, "ink")
    canvas.rect(x + 2, y + 2, 20, 2, "ink")
    canvas.rect(x + 3, y + 4, 18, 1, "ink")
    canvas.rect(x + 7, y, 10, 1, "shine")
    canvas.rect(x + 4, y + 1, 16, 1, "metal")
    canvas.rect(x + 3, y + 2, 18, 1, "metal")
    canvas.rect(x + 3, y + 3, 18, 1, "shade")
    canvas.rect(x + 4, y + 4, 16, 1, "shade")
    for window in (x + 6, x + 9, x + 12, x + 15):
        canvas.put(window, y + 2, "lamp")
    # Neck.
    canvas.rect(x + 10, y + 5, 4, 2, "ink")
    canvas.rect(x + 11, y + 5, 2, 1, "shade")
    # Nacelles, with a pulse that changes length.
    canvas.rect(x, y + 6, 7, 2, "ink")
    canvas.rect(x + 17, y + 6, 7, 2, "ink")
    canvas.rect(x + 1, y + 6, 5, 1, "metal")
    canvas.rect(x + 18, y + 6, 5, 1, "metal")
    canvas.rect(x + 1, y + 7, 5, 1, "shade")
    canvas.rect(x + 18, y + 7, 5, 1, "shade")
    pulse = frame % 3
    canvas.put(x + 6, y + 6, "engine")
    canvas.put(x + 23, y + 6, "engine")
    if pulse >= 1:
        canvas.put(x + 7, y + 6, "amber")
        canvas.put(x + 24, y + 6, "amber")
    if pulse == 2:
        canvas.put(x + 8, y + 7, "gold")
        canvas.put(x + 25, y + 7, "gold")


def _console(canvas, frame, error=False):
    canvas.rect(0, 28, W, H - 28, "console")
    canvas.rect(2, 28, W - 4, 1, "spill")
    canvas.frame(0, 28, W, H - 28, "ink")
    canvas.rect(3, 30, 22, 5, "ink")
    canvas.rect(4, 31, 20, 3, "screen")
    sweep = 4 + (frame * 3) % 18
    canvas.rect(sweep, 31, 1, 3, "alarm" if error else "trace")
    for index, x in enumerate(range(30, 74, 4)):
        blink = (index + frame) % 5
        if error:
            color = "alarm" if blink else "shade"
        elif blink == 0:
            color = "dim"
        elif blink == 1:
            color = "gold"
        elif blink == 2:
            color = "amber"
        else:
            color = "lamp"
        canvas.rect(x, 31, 2, 2, color)
        canvas.put(x, 30, "ink")
    canvas.rect(4, 34, 70, 1, "panel")


def paint(frame, error=False):
    canvas = Canvas()
    canvas.rect(0, 0, W, H, "void")
    _window(canvas, frame)
    _console(canvas, frame, error=error)
    return canvas


def enterprise():
    """Spock with a tricorder. Pixel art provided by the project author."""
    width, height = 36, 34

    def portrait(trace: str) -> list[str]:
        grid = [["."] * width for _ in range(height)]

        def put(x, y, color, force=False):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < width and 0 <= y < height and (force or grid[y][x] == "."):
                grid[y][x] = color

        for y in range(2, 16):
            for x in range(6, 22):
                dx = (x - 13) / 8
                dy = (y - 8) / 7
                if dx * dx + dy * dy < 1.15:
                    put(x, y, "k")
        for x, y in ((5, 8), (5, 9), (4, 9), (22, 7), (23, 8), (23, 9)):
            put(x, y, "s", force=True)
        put(4, 8, "k")
        put(24, 8, "k")
        for y in range(6, 16):
            for x in range(8, 18):
                dx = (x - 13) / 5.2
                dy = (y - 11) / 5.5
                if dx * dx + dy * dy < 1:
                    put(x, y, "s", force=True)
        for y in range(8, 15):
            put(15, y, "d", force=True)
            put(16, y, "d", force=True)
        put(11, 10, "e", force=True)
        put(12, 10, "e", force=True)
        put(14, 11, "e", force=True)
        put(15, 11, "e", force=True)
        put(11, 9, "k", force=True)
        put(14, 10, "k", force=True)
        for y in range(16, 19):
            for x in range(12, 16):
                put(x, y, "d", force=True)
        for y in range(19, 32):
            for x in range(6, 24):
                if y > 28 and (x < 8 or x > 20):
                    continue
                put(x, y, "b", force=True)
        for x, y in ((13, 23), (14, 23), (15, 23), (14, 22), (14, 24), (13, 24), (15, 24)):
            put(x, y, "g", force=True)
        for y in range(22, 28):
            for x in range(20, 28):
                put(x, y, "s" if y > 24 else "b", force=True)
        for x in range(24, 28):
            put(x, 25, "g", force=True)
        for y in range(16, 30):
            for x in range(27, 35):
                put(x, y, "m", force=True)
        for y in range(18, 26):
            for x in range(29, 33):
                put(x, y, "o", force=True)
        for index, color in enumerate(trace):
            if color != ".":
                put(29 + index, 21, color, force=True)
        put(28, 17, "k", force=True)
        put(33, 17, "k", force=True)
        return ["".join(row) for row in grid]

    palette = {
        "k": "#16121C",
        "s": "#E8B082",
        "d": "#B07048",
        "e": "#1E1614",
        "b": "#3A6A9E",
        "g": "#E6B44A",
        "m": "#6E7480",
        "o": "#E87820",
        "y": "#F8D050",
        "R": "#E06B6B",
    }
    frames = (
        portrait("yyyy"),
        portrait("yy.y"),
        portrait("y.yy"),
        portrait(".yyy"),
    )
    for frame in frames:
        if len(frame) != height or any(len(row) != width for row in frame):
            raise SystemExit("spock frame is not 36 by 34")
    return palette, [list(frame) for frame in frames], portrait("RRRR")


def scene():
    frames = [paint(frame).rows() for frame in range(FRAMES)]
    error = paint(0, error=True).rows()
    order = list(COLORS)
    palette = {
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]: COLORS[name]
        for i, name in enumerate(order)
    }
    return palette, frames, error


def engine_letter():
    return "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[list(COLORS).index("engine")]


if __name__ == "__main__":
    _palette, frames, _error = scene()
    print(len(frames), len(frames[0]), len(frames[0][0]), frames[0] != frames[4])
    print("engine", engine_letter())
