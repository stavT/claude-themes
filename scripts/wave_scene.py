"""Original pixel curl for the Great Wave theme. Not a copy of the print."""

BASE = [
    "..........CCCCC.........",
    ".......CCCBBBBBCC.......",
    ".....CCBBBBBBBBBBCc.....",
    "....CBBBBBDDDDBBBBCc....",
    "...CBBBBDD....DDBBBCc.c.",
    "..CBBBBD.......cDBBBCcc.",
    "..CBBBD..........cBBBc..",
    ".CBBBD............cBc.c.",
    ".CBBBD.............c....",
    "CBBBBD..................",
    "CBBBBBD.................",
    "BBBBBBBD.......w..ww....",
    "BBBBBBBBDwwww.wwwwwwwww.",
    "BBBBBBBBBBBBBBBBBBBBBBBB",
]

# Claws and spray reach, and the lip sits one step higher.
REACH = [
    ".........CCCCCC.........",
    ".......CCCBBBBBCC.c.....",
    ".....CCBBBBBBBBBBCcc....",
    "....CBBBBBDDDDBBBBC.c...",
    "...CBBBBDD....DDBBBCcc..",
    "..CBBBBD........DBBBCc..",
    "..CBBBD..........cBBBc..",
    ".CBBBD............cBc...",
    ".CBBBD.............c....",
    "CBBBBD..................",
    "CBBBBBD.................",
    "BBBBBBBD.......w..ww....",
    "BBBBBBBBDwwww.wwwwwwwww.",
    "BBBBBBBBBBBBBBBBBBBBBBBB",
]

# The lip drops, a claw drips, and the spray breaks up.
DRIP = [
    "..........CCCCC.........",
    ".......CCCBBBBBCC.......",
    ".....CCBBBBBBBBBBC......",
    "....CBBBBBDDDDBBBBCc....",
    "...CBBBBDD....DDBBBCc...",
    "..CBBBBD.......cDBBBC...",
    "..CBBBD..........cBBBcc.",
    ".CBBBD............cBc.c.",
    ".CBBBD.............cc...",
    "CBBBBD..................",
    "CBBBBBD.................",
    "BBBBBBBD......ww..ww....",
    "BBBBBBBBDwwww.wwwwwwwww.",
    "BBBBBBBBBBBBBBBBBBBBBBBB",
]

# Spray flicks the other way and one drop hangs under the tip.
FLICK = [
    "..........CCCCC.........",
    ".......CCCBBBBBCCc......",
    ".....CCBBBBBBBBBBCc.....",
    "....CBBBBBDDDDBBBBCc....",
    "...CBBBBDD....DDBBBC..c.",
    "..CBBBBD.......cDBBBCc..",
    "..CBBBD..........cBBB.cc",
    ".CBBBD.............Bc...",
    ".CBBBD.............c....",
    "CBBBBD............c.....",
    "CBBBBBD.................",
    "BBBBBBBD.........w.ww...",
    "BBBBBBBBDwww..wwwwwwwww.",
    "BBBBBBBBBBBBBBBBBBBBBBBB",
]


def wave():
    palette = {
        "B": "#1A4E86",
        "D": "#0C2848",
        "C": "#F3E6D0",
        "c": "#FFF8EA",
        "w": "#E4D3B0",
    }
    for frame in (BASE, REACH, DRIP, FLICK):
        if len(frame) != 14 or any(len(row) != 24 for row in frame):
            raise RuntimeError("wave grid must stay 24 by 14")
    return palette, [BASE, REACH, DRIP, FLICK], [row for row in BASE]
