"""Pixel crest for the Great Wave theme.

The grid is a 32 by 13 quantization of the public-domain print, matched to the
reference still of that print. Sky is transparent. N is deep navy, B is faded
Prussian, W is the foam. The other frames only move a few foam pixels.
"""

CREST = [
    "................WWWWW...........",
    "...............WWBBBW...........",
    "..............WWBBWWWWW.........",
    "..........WWWWWBBBWBBBW.........",
    ".........WWNNNNNBWBWWWWWW.......",
    ".......WWWBNNNNNNWWWWWBBWW......",
    ".......WWNNNNNNNNBBWBWWBWWW.....",
    ".......WWNNNNBNNNNWNBBBBWWW.....",
    "WW.WWWWWWWNNNNNNNNBWWWWBBWW.....",
    "NWWWWWWWWWWBNNNNBWWWWBWWWWW.....",
    "WWWWWBWWWWWWBNNNBWWWWWBBWWW.....",
    "WBWBWWNWWWWBWWBNWWWWWWWWWW......",
    "BBBBNWWWBNNNWWNNWWW.WWWWWW......",
]

# Spray tucked.
HOLD = [
    "................WWWW............",
    "...............WWBBBW...........",
    "..............WWBBWWWWW.........",
    "..........WWWWWBBBWBBBW.........",
    ".........WWNNNNNBWBWWWWWW.......",
    ".......WWWBNNNNNNWWWWWBBWW......",
    ".......WWNNNNNNNNBBWBWWBWWW.....",
    ".......WWNNNNBNNNNWNBBBBWWW.....",
    "WW.WWWWWWWNNNNNNNNBWWWWBBWW.....",
    "NWWWWWWWWWWBNNNNBWWWWBWWWWW.....",
    "WWWWWBWWWWWWBNNNBWWWWWBBWWW.....",
    "WBWBWWNWWWWBWWBNWWWWWWWWWW......",
    "BBBBNWWWBNNNWWNNWWW.WWWWWW......",
]

# A claw drops one cell.
DRIP = [
    "................WWWWW...........",
    "...............WWBBBW...........",
    "..............WWBBWWWWW.........",
    "..........WWWWWBBBWBBBW.........",
    ".........WWNNNNNBWBWWWWWW.......",
    ".......WWWBNNNNNNWWWWWBBWWW.....",
    ".......WWNNNNNNNNBBWBWWBWWW.....",
    ".......WWNNNNBNNNNWNBBBBWWW.....",
    "WW.WWWWWWWNNNNNNNNBWWWWBBWW.....",
    "NWWWWWWWWWWBNNNNBWWWWBWWWWW.....",
    "WWWWWBWWWWWWBNNNBWWWWWBBWWW.....",
    "WBWBWWNWWWWBWWBNWWWWWWWWWW......",
    "BBBBNWWWBNNNWWNNWWW.WWWWWW......",
]

# Spray flicks left.
FLICK = [
    "...............WWWWW............",
    "...............WWBBBW...........",
    "..............WWBBWWWWW.........",
    "..........WWWWWBBBWBBBW.........",
    ".........WWNNNNNBWBWWWWWW.......",
    ".......WWWBNNNNNNWWWWWBBWW......",
    ".......WWNNNNNNNNBBWBWWBWWW.....",
    ".......WWNNNNBNNNNWNBBBBWWW.....",
    "WW.WWWWWWWNNNNNNNNBWWWWBBWW.....",
    "NWWWWWWWWWWBNNNNBWWWWBWWWWW.....",
    "WWWWWBWWWWWWBNNNBWWWWWBBWWW.....",
    "WBWBWWNWWWWBWWBNWWWWWWWWWW......",
    "BBBBNWWWBNNNWWNNWWW.WWWWWW......",
]


def wave():
    palette = {
        "N": "#10243C",
        "B": "#3C6484",
        "W": "#E4D6BA",
    }
    frames = (HOLD, CREST, DRIP, FLICK)
    for frame in frames:
        if len(frame) != 13 or any(len(row) != 32 for row in frame):
            raise RuntimeError("wave grid must stay 32 by 13")
    return palette, [list(frame) for frame in frames], [row for row in CREST]
