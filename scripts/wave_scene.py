"""Original pixel curl for the Great Wave theme. Not a copy of the print."""


def wave():
    palette = {
        "B": "#143A66",
        "I": "#2E6FA3",
        "C": "#F4E7D2",
        "F": "#FFF8EA",
        "S": "#C4A574",
    }
    still = [
        "........CCCCC...........",
        ".....CCCIBBBBBC.........",
        "...CCIBBBBBBBBBBC.......",
        "..CIBBBBBBBBBBBBBC......",
        ".CIBBBCCCCCCBBBBBC......",
        "CIBBCC......CBBBBC......",
        "IBBC........CBBBB.......",
        "BBC........CBBB.........",
        "BC.......CCBB...........",
        "C.....CCCCB.............",
        "..CCCCCCCC..............",
        "........................",
    ]
    claw = [
        ".......FFFCCCFF.........",
        ".....CCCIBBBBBCF........",
        "...CCIBBBBBBBBBBC.......",
        "..CIBBBBBBBBBBBBBC......",
        ".CIBBBCCCCCCBBBBBC......",
        "CIBBCC......CBBBBC......",
        "IBBC........CBBBB.......",
        "BBC........CBBB.........",
        "BC.......CCBB...........",
        "C.....CCCCB.............",
        "..CCCCCCCC..............",
        "........................",
    ]
    drip = [
        "........CCCCC...........",
        ".....CCCIBBBBBC.........",
        "...CCIBBBBBBBBBBFC......",
        "..CIBBBBBBBBBBBBBC......",
        ".CIBBBCCCCCCBBBBBC......",
        "CIBBCC......CBBBBC......",
        "IBBC........CBBBB.......",
        "BBC........CBBB.........",
        "BC.......CCBBF..........",
        "C.....CCCCB.............",
        "..CCCCCCCC..............",
        "..........F.............",
    ]
    error = [
        "........CCCCC...........",
        ".....CCCIBBBBBC.........",
        "...CCIBBBBBBBBBBC.......",
        "..CIBBBBBBBBBBBBBC......",
        ".CIBBBSSSSSSBBBBBC......",
        "CIBBSS......SBBBBC......",
        "IBBS........SBBBB.......",
        "BBS........SBBB.........",
        "BS.......SSBB...........",
        "S.....SSSSB.............",
        "..SSSSSSSS..............",
        "........................",
    ]
    return palette, [still, claw, drip, claw], error
