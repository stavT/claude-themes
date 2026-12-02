#!/usr/bin/env python3
"""Spock banner: a bridge window, a starfield, and a geometric salute.

Original pixel scene. No face.
"""

import math

W, H = 64, 32
FRAMES = 12

BAYER = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)

COLORS = {
    "void": "#070B16",
    "space": "#10182E",
    "navy": "#1A3058",
    "nebula": "#3C4C86",
    "dust": "#6A587C",
    "dim": "#5C6C88",
    "star": "#C9D7EE",
    "hot": "#F7FBFF",
    "ink": "#04060C",
    "rim": "#8EC4E4",
    "frame": "#24344E",
    "rivet": "#8AA0B8",
    "console": "#101828",
    "panel": "#1C2A40",
    "lamp": "#7EB6D9",
    "gold": "#C4A574",
    "amber": "#E6C36A",
    "screen": "#123044",
    "trace": "#8FD0D0",
    "metal": "#C5D0DC",
    "shade": "#7E8C9C",
    "shine": "#F2F6FA",
    "tip": "#FFFFFF",
    "planet": "#8E7A9A",
    "ring": "#D5C6B0",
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

    def disc(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if rx and ry and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.put(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        steps = max(abs(int(x1) - int(x0)), abs(int(y1) - int(y0)), 1)
        for i in range(steps + 1):
            t = i / steps
            self.put(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), color)

    def dither(self, x, y, w, h, a, b, t):
        threshold = max(0, min(16, int(t * 16)))
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                if 0 <= xx < W and 0 <= yy < H and BAYER[yy % 4][xx % 4] < threshold:
                    self.px[yy][xx] = b
                elif 0 <= xx < W and 0 <= yy < H and a is not None:
                    self.px[yy][xx] = a

    def rows(self):
        order = list(COLORS)
        letter = {name: "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, name in enumerate(order)}
        return ["".join(letter[self.px[y][x]] for x in range(W)) for y in range(H)]


def _window(canvas, frame):
    canvas.rect(0, 0, 44, 22, "space")
    canvas.dither(4, 3, 36, 16, "space", "navy", 0.55)
    canvas.dither(10, 5, 22, 10, "navy", "nebula", 0.42 + 0.08 * math.sin(frame / 3))
    canvas.disc(16, 9, 4, 3, "planet")
    canvas.dither(14, 8, 4, 3, "planet", "dust", 0.45)
    for x in range(8, 25):
        y = 8 + (x - 8) // 8
        if ((x - 16) / 6) ** 2 + ((y - 9) / 4) ** 2 > 1:
            canvas.put(x, y, "ring")
    for i in range(36):
        x = (i * 17 + 5) % 38 + 3
        y = (i * 11 + 3) % 14 + 3
        if canvas.px[y][x] in {"planet", "dust", "ring"}:
            continue
        phase = (i + frame) % 6
        if phase == 0:
            canvas.put(x, y, "hot")
            if i % 5 == 0:
                canvas.put(x - 1, y, "star")
                canvas.put(x + 1, y, "star")
                canvas.put(x, y - 1, "star")
                canvas.put(x, y + 1, "star")
        elif phase == 1:
            canvas.put(x, y, "star")
        elif phase == 2:
            canvas.put(x, y, "dim")
    canvas.frame(1, 1, 42, 20, "ink")
    canvas.frame(2, 2, 40, 18, "rim")
    canvas.frame(3, 3, 38, 16, "frame")
    for rx in (4, 40):
        for ry in (3, 18):
            canvas.put(rx, ry, "rivet")
    canvas.rect(1, 20, 42, 2, "frame")
    canvas.rect(2, 20, 40, 1, "rim")


def _console(canvas, frame):
    canvas.rect(0, 22, W, 10, "console")
    canvas.dither(0, 22, W, 2, "console", "panel", 0.7)
    canvas.frame(0, 22, W, 10, "ink")
    canvas.rect(2, 24, 22, 6, "ink")
    canvas.rect(3, 25, 20, 4, "screen")
    for i in range(16):
        height = 1 + ((i * 3 + frame) % 4)
        canvas.rect(4 + i, 29 - height, 1, height, "trace" if (i + frame) % 5 else "lamp")
    for i, x in enumerate(range(26, 44, 3)):
        color = ("lamp", "gold", "amber", "dim")[(i + frame) % 4]
        canvas.rect(x, 26, 2, 2, color)
        canvas.put(x, 25, "ink")
    canvas.rect(26, 29, 16, 2, "panel")
    canvas.put(28, 29, "gold")
    canvas.put(32, 29, "lamp")
    canvas.put(36, 29, "amber")


SALUTE = (
    "  ^^^   ^^^ ",
    "  ###   ### ",
    "  ###   ### ",
    "  ###   ### ",
    "  ###   ### ",
    "  #+#   ### ",
    " ###########",
    "############",
    "t###########",
    "t###########",
    " ###########",
    "  ######### ",
    "   #######  ",
    "    #####   ",
    "    #ggg#   ",
    "    #####   ",
)


def _hand(canvas, frame):
    """A connected two-finger salute. The gap between the fingers stays empty."""
    rise = min(6, frame)
    origin_x, origin_y = 49, 14 - rise
    cells = []
    shown = SALUTE[: 2 + rise] + SALUTE[6:]
    for dy, row in enumerate(shown):
        for dx, mark in enumerate(row):
            if mark != " ":
                cells.append((origin_x + dx, origin_y + dy, mark))
    for x, y, _mark in cells:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            canvas.put(x + ox, y + oy, "ink")
    for x, y, mark in cells:
        canvas.put(x, y, {"^": "tip", "+": "shine", "g": "gold", "t": "shade"}.get(mark, "metal"))


def paint(frame, error=False):
    canvas = Canvas()
    _window(canvas, frame)
    _console(canvas, frame)
    _hand(canvas, frame)
    if error:
        for y in range(22, H):
            for x in range(0, 24, 2):
                canvas.put(x, y, "alarm")
        canvas.rect(3, 25, 20, 1, "alarm")
    return canvas


def scene():
    frames = [paint(frame).rows() for frame in range(FRAMES)]
    error = paint(0, error=True).rows()
    order = list(COLORS)
    palette = {
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]: COLORS[name]
        for i, name in enumerate(order)
    }
    return palette, frames, error


def tip_letter():
    return "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[list(COLORS).index("tip")]


if __name__ == "__main__":
    palette, frames, _error = scene()
    print(len(frames), len(frames[0]), len(frames[0][0]), len(palette), frames[0] != frames[6])
    print("tip", tip_letter())
