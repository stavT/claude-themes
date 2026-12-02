"""Pixel crest for the Great Wave theme.

Three flat colors: N is deep navy, B is Prussian blue, W is cream foam. The
crest hooks over an empty interior, and the claw tips are the only foam.
The other frames move a claw pixel.
"""

CREST = [
    ".............WWWWW..........",
    "...........WWBBBBWW.........",
    ".........WWBBBBBBBWW........",
    "........WBBBBBNNBBBBW.......",
    ".......WBBBBN...NBBBBW......",
    "......WBBBN.......NBBBWW....",
    ".....WBBBN.........WBBBW....",
    "....WBBBN...........WBW.W...",
    "...WBBBN...............W.W..",
    "...WBBN...................W.",
    "..WBBBN.....................",
    "..WBBBBN...........WW.......",
    ".WBBBBBN..........WBBW......",
    ".WBBBBBBN........WBBBBW.....",
    "WBBBBBBBBNNNNWWBBBBBBBWWW...",
    "NNNNNNNNNNNNNNNNNNNNNNNNNNNN",
]

HOLD = [
    ".............WWWW...........",
    "...........WWBBBBWW.........",
    ".........WWBBBBBBBWW........",
    "........WBBBBBNNBBBBW.......",
    ".......WBBBBN...NBBBBW......",
    "......WBBBN.......NBBBWW....",
    ".....WBBBN.........WBBBW....",
    "....WBBBN...........WBW.W...",
    "...WBBBN...............W.W..",
    "...WBBN...................W.",
    "..WBBBN.....................",
    "..WBBBBN...........WW.......",
    ".WBBBBBN..........WBBW......",
    ".WBBBBBBN........WBBBBW.....",
    "WBBBBBBBBNNNNWWBBBBBBBWWW...",
    "NNNNNNNNNNNNNNNNNNNNNNNNNNNN",
]

DRIP = [
    ".............WWWWW..........",
    "...........WWBBBBWW.........",
    ".........WWBBBBBBBWW........",
    "........WBBBBBNNBBBBW.......",
    ".......WBBBBN...NBBBBW......",
    "......WBBBN.......NBBBWW....",
    ".....WBBBN.........WBBBW....",
    "....WBBBN...........WBW.W...",
    "...WBBBN...............W.WW.",
    "...WBBN...................W.",
    "..WBBBN.....................",
    "..WBBBBN...........WW.......",
    ".WBBBBBN..........WBBW......",
    ".WBBBBBBN........WBBBBW.....",
    "WBBBBBBBBNNNNWWBBBBBBBWWW...",
    "NNNNNNNNNNNNNNNNNNNNNNNNNNNN",
]

FLICK = [
    ".............WWWWW..........",
    "...........WWBBBBWW.........",
    ".........WWBBBBBBBWW........",
    "........WBBBBBNNBBBBW.......",
    ".......WBBBBN...NBBBBW......",
    "......WBBBN.......NBBBWWW...",
    ".....WBBBN.........WBBBW....",
    "....WBBBN...........WBW.W...",
    "...WBBBN...............W.W..",
    "...WBBN...................W.",
    "..WBBBN.....................",
    "..WBBBBN...........WWW......",
    ".WBBBBBN..........WBBW......",
    ".WBBBBBBN........WBBBBW.....",
    "WBBBBBBBBNNNNWWBBBBBBBWWW...",
    "NNNNNNNNNNNNNNNNNNNNNNNNNNNN",
]


def wave():
    palette = {
        "N": "#10243C",
        "B": "#1A4E96",
        "W": "#E8D6B0",
    }
    frames = (HOLD, CREST, DRIP, FLICK)
    for frame in frames:
        if len(frame) != 16 or any(len(row) != 28 for row in frame):
            raise RuntimeError("wave grid must stay 28 by 16")
    return palette, [list(frame) for frame in frames], [row for row in CREST]
