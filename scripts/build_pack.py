#!/usr/bin/env python3
"""Write pack/<id>/theme.json for the five v1 themes."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spock_scene import enterprise
from wave_scene import wave


def rows(*lines: str) -> list[str]:
    if len(lines) != 12:
        raise SystemExit(f"expected 12 rows, got {len(lines)}")
    for index, line in enumerate(lines):
        if len(line) != 20:
            raise SystemExit(f"row {index} width {len(line)}: {line!r}")
    return list(lines)


def mix(a: str, b: str, t: float) -> str:
    def channel(h: str, i: int) -> int:
        return int(h.lstrip("#")[i : i + 2], 16)

    values = [round(channel(a, i) * (1 - t) + channel(b, i) * t) for i in (0, 2, 4)]
    return "#{:02X}{:02X}{:02X}".format(*values)


def terminal(bg, fg, accent, red, green, yellow, blue, purple, cyan):
    black = mix(fg, bg, 0.92)
    bright = lambda color: mix(color, "#FFFFFF", 0.35)
    return {
        "background": bg,
        "foreground": fg,
        "cursorColor": accent,
        "selectionBackground": mix(accent, bg, 0.78),
        "black": black,
        "red": red,
        "green": green,
        "yellow": yellow,
        "blue": blue,
        "purple": purple,
        "cyan": cyan,
        "white": fg,
        "brightBlack": bright(black),
        "brightRed": bright(red),
        "brightGreen": bright(green),
        "brightYellow": bright(yellow),
        "brightBlue": bright(blue),
        "brightPurple": bright(purple),
        "brightCyan": bright(cyan),
        "brightWhite": "#FFFFFF",
    }


SPOCK_1 = rows(
    "....................",
    "......hhhhhh........",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc........",
    "......bbbbbb........",
    ".....bbbbbbbb.......",
    ".....bddddddb.......",
    "......bbbbbb........",
    "....................",
    "....................",
)
SPOCK_2 = rows(
    "....................",
    ".....hhhhhhhh.......",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc........",
    "......bbbbbb........",
    ".....bbbbbbbb.......",
    ".....bddddddb.......",
    "......bbbbbb........",
    "....................",
    "....................",
)
SPOCK_4 = rows(
    "....................",
    "......hhhhhh........",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc..c.c...",
    "......bbbbbb...c....",
    ".....bbbbbbbb..c....",
    ".....bddddddb.......",
    "......bbbbbb........",
    "....................",
    "....................",
)
SPOCK_ERR = rows(
    "....................",
    "......hhhhhh........",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc........",
    "......rrrrrr........",
    ".....rrrrrrrr.......",
    ".....rddddddr.......",
    "......rrrrrr........",
    "....................",
    "....................",
)


def tardis(lamp: str) -> list[str]:
    return rows(
        "....................",
        "........" + lamp * 4 + "........",
        "......." + lamp * 4 + ".........",
        "......bbbbbbbb......",
        "......bwwwwwwb......",
        "......bwwwwwwb......",
        "......bbbbbbbb......",
        "......bwwwwwwb......",
        "......bwbbbwwb......",
        "......bbbbbbbb......",
        "......bbbkkbbb......",
        "....................",
    )


REBEL_CLOSED = rows(
    "....................",
    "............mmmm....",
    "....................",
    "......oooooooo......",
    ".....foooooooof.....",
    "....ffooooooooff....",
    ".....foooooooof.....",
    "......oooooooo......",
    "....................",
    "....................",
    "....................",
    "....................",
)
REBEL_OPEN = rows(
    "....................",
    "............mmmm....",
    "..ffff..............",
    "......oooooooo......",
    ".....foooooooof.....",
    "....ffooooooooff....",
    ".....foooooooof.....",
    "......oooooooo......",
    "..ffff..............",
    "....................",
    "....................",
    "....................",
)
REBEL_ERR = rows(
    "....................",
    "............mmmm....",
    "..ffff..............",
    "......rrrrrrrr......",
    ".....frrrrrrrrf.....",
    "....ffrrrrrrrrff....",
    ".....frrrrrrrrf.....",
    "......rrrrrrrr......",
    "..ffff..............",
    "....................",
    "....................",
    "....................",
)
DUNE_1 = rows(
    "....................",
    "....................",
    ".................u..",
    "................uvu.",
    "................uuu.",
    "...............uuuu.",
    "........ssssssssssss",
    "......ssssssssssssss",
    "....ssssssssssssssss",
    "..dddddddddddddddddd",
    ".ddddddddddddddddddd",
    "dddddddddddddddddddd",
)
DUNE_4 = rows(
    "....................",
    "....................",
    ".................u..",
    "................uvu.",
    "................uuu.",
    "...............uuuu.",
    "........ssssssssssss",
    "......sswwwwssssssss",
    "....ssssssssssssssss",
    "..dddddddddddddddddd",
    ".ddddddddddddddddddd",
    "dddddddddddddddddddd",
)
DUNE_ERR = rows(
    "....................",
    "....................",
    ".................u..",
    "................uvu.",
    "................uuu.",
    "...............uuuu.",
    "........ssss..ssssss",
    "......sssss..sssssss",
    "....ssssss..ssssssss",
    "..dddddd..dddddddddd",
    ".dddddd..ddddddddddd",
    "dddddd..dddddddddddd",
)


def jungle(fly: str) -> list[str]:
    return rows(
        "..............lll...",
        ".............lllll..",
        "............lllllll.",
        "...........llltlll..",
        "..........llttttll..",
        ".........llttttttl..",
        "............tt" + fly + "tt..",
        "............tttt....",
        "...........tttttt...",
        "..........mmmmmmm...",
        "........mmmmmmmmmm..",
        "......mmmmmmmmmmmm..",
    )


def jungle_error() -> list[str]:
    return rows(
        "..............rrr...",
        ".............rrrrr..",
        "............rrrrrrr.",
        "...........rrrtlll..",
        "..........llttttll..",
        ".........llttttttl..",
        "............tt..tt..",
        "............tttt....",
        "...........tttttt...",
        "..........mmmmmmm...",
        "........mmmmmmmmmm..",
        "......mmmmmmmmmmmm..",
    )


def monolith(eye: str) -> list[str]:
    return rows(
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwkkwwww",
        "............ww" + eye + "wwwww",
        "............wwkkwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
    )


def _pixel_art(spec: dict) -> dict:
    if spec["id"] == "spock":
        palette, frames, _error = enterprise()
        return {"palette": palette, "fps": 4, "frames": frames}
    if spec["id"] == "great-wave":
        palette, frames, _error = wave()
        return {"palette": palette, "fps": 4, "frames": frames}
    return {"palette": spec["palette"], "fps": 4, "frames": spec["frames"]}


def _error_frame(spec: dict):
    if spec["id"] == "spock":
        _palette, _frames, error = enterprise()
        return error
    if spec["id"] == "great-wave":
        _palette, _frames, error = wave()
        return error
    return spec["err_frame"]


def document(spec: dict) -> dict:
    colors = spec["colors"]
    term = terminal(
        colors["bg"],
        colors["fg"],
        colors["accent"],
        colors["red"],
        colors["green"],
        colors["yellow"],
        colors["blue"],
        colors["purple"],
        colors["cyan"],
    )
    return {
        "$schema": "https://github.com/stavT/claude-themes/blob/main/docs/theme.schema.json",
        "id": spec["id"],
        "name": spec["name"],
        "tagline": spec["tagline"],
        "emoji": spec["emoji"],
        "description": spec["description"],
        "universe": spec["universe"],
        "author": "themes",
        "tags": spec["tags"],
        "colors": {
            "accent": colors["accent"],
            "secondary": colors["sec"],
            "muted": colors["muted"],
        },
        "banner": spec["banner"],
        "pixelArt": _pixel_art(spec),
        "quotes": spec["quotes"],
        "spinnerVerbs": spec["spinner"],
        "durationLines": spec["duration"],
        "status": {
            "idle": spec["idle"],
            "working": spec["working"],
            **({"activities": spec["activities"]} if spec.get("activities") else {}),
        },
        "welcome": spec["welcome"],
        "persona": [spec["persona"]],
        **({"glyph": spec["glyph"]} if spec.get("glyph") else {}),
        **({"presentation": spec["presentation"]} if spec.get("presentation") else {}),
        "moods": {
            "error": {
                "status": spec["err_status"],
                "quotes": [spec["err_quote"]],
                "frames": [_error_frame(spec)],
            },
            "success": {"status": spec["ok_status"], "quotes": [spec["ok_quote"]]},
        },
        "wallpapers": [{"name": spec["tagline"], "file": "assets/wallpaper.jpg"}],
        "terminal": {
            "name": f"Claude · {spec['name']}",
            **term,
            "effects": {
                "backgroundImage": "assets/wallpaper.jpg",
                "backgroundImageOpacity": 0.85,
                "backgroundImageStretchMode": "uniformToFill",
                "shader": spec["shader"],
            },
        },
    }


THEMES = [
    {
        "id": "spock",
        "name": "Spock",
        "emoji": "🖖",
        "glyph": "✦",
        "tagline": "Science on the bridge",
        "universe": "Star Trek",
        "description": "A desert world from orbit on the science-station window. A small ship idles beside the card while the nacelles pulse.",
        "presentation": "window",
        "tags": ["star-trek", "spock", "space"],
        "shader": "stars",
        "banner": [" [======] ", " |*  *|   ", " [______] "],
        "colors": {"bg": "#0B1020", "fg": "#D6E4F0", "accent": "#7EB6D9", "sec": "#C4A574", "muted": "#7A8BA3", "red": "#E06B6B", "green": "#7DCEA0", "yellow": "#E6C36A", "blue": "#7EB6D9", "purple": "#B7A4E0", "cyan": "#8FD0D0"},
        "quotes": ["The conclusion follows from the data.", "Fascinating. The tests are logical.", "A likely hypothesis. We will test it.", "Improbable is not impossible. Check the log.", "I have considered the alternatives.", "The diff agrees with the premise."],
        "spinner": ["Considering the variables", "Discarding the unlikely", "Checking the premise", "Sweeping the scanner", "Running the calculation"],
        "duration": ["Considered for {d}", "Computed in {d}"],
        "idle": "on the bridge",
        "activities": ["on the bridge", "at the science station"],
        "working": "computing",
        "welcome": "Spock: the variables are accounted for.",
        "persona": "You speak with calm precision, in short sentences, with at most one image of a star, a console light, or a raised hand per reply. You do not claim to be a television character, and you do not quote a show.",
        "err_status": "the hypothesis failed",
        "err_quote": "the hypothesis failed",
        "ok_status": "logic prevails",
        "ok_quote": "logic prevails",
        "palette": {"h": "#2C2416", "s": "#F0D2B4", "e": "#F7F7F2", "p": "#1A1A1A", "c": "#C4A574", "b": "#7EB6D9", "d": "#1E4A6E", "r": "#E06B6B"},
        "frames": [SPOCK_1, SPOCK_2, SPOCK_2, SPOCK_4],
        "err_frame": SPOCK_ERR,
    },
    {
        "id": "tardis",
        "name": "TARDIS",
        "emoji": "💙",
        "tagline": "A blue box with the lamp on",
        "universe": "Doctor Who",
        "description": "A blue police box on a dark street. The roof lamp blinks amber, and red when a check fails.",
        "tags": ["doctor-who", "tardis"],
        "shader": "glow",
        "banner": ["  ______  ", " |[][][]| ", " |__||__| "],
        "colors": {"bg": "#071018", "fg": "#E8EEF2", "accent": "#7EB6FF", "sec": "#E8A84A", "muted": "#8AA0B5", "red": "#E07A7A", "green": "#7DCEA0", "yellow": "#E8A84A", "blue": "#7EB6FF", "purple": "#C4B0E8", "cyan": "#8FD4E0"},
        "quotes": ["The lamp is on. The door is open.", "Wrong corridor. Right century.", "Hold on. The coordinates just shifted.", "All of time, and we are in this file.", "The blue box hums when the tests pass.", "Step in. The room continues."],
        "spinner": ["Spinning the lamp", "Checking the coordinates", "Opening the door", "Humming in the dark", "Landing softly"],
        "duration": ["Travelled for {d}", "Landed in {d}"],
        "idle": "lamp lit",
        "working": "materialising",
        "welcome": "TARDIS: the door is open.",
        "persona": "You sound like a warm guide in a blue box, curious, with at most one image of a lamp, a door, or a corridor per reply. You do not claim to be the Doctor, and you do not quote a show.",
        "err_status": "lamp red",
        "err_quote": "Wrong landing. Read the error.",
        "ok_status": "landed",
        "ok_quote": "Solid ground. Tests passed.",
        "palette": {"b": "#3D6FBF", "w": "#F4F7FB", "y": "#E8A84A", "k": "#0A1628", "r": "#E06B6B"},
        "frames": [tardis("k"), tardis("y"), tardis("k"), tardis("y")],
        "err_frame": tardis("r"),
    },
    {
        "id": "rebel",
        "name": "Rebel",
        "emoji": "✨",
        "tagline": "One pass over a pale moon",
        "universe": "Star Wars",
        "description": "An orange starfighter crosses a pale moon. The foils open for the run, and the hull goes red when a check fails.",
        "tags": ["star-wars", "rebel"],
        "shader": "stars",
        "banner": ["  __/\\__  ", " /_||||_\\ ", "   /  \\   "],
        "colors": {"bg": "#100E0C", "fg": "#F0E6D2", "accent": "#E07A3D", "sec": "#C4B49A", "muted": "#A89880", "red": "#E06B5A", "green": "#8FBF7A", "yellow": "#E6C36A", "blue": "#7EA0C4", "purple": "#C4A0B0", "cyan": "#8FB8B0"},
        "quotes": ["The foils are locked.", "Stay low. The moon is bright.", "One pass. Make the patch count.", "The hull is orange against the black.", "Trust the run. Read the scope.", "We have a window. Take it."],
        "spinner": ["Locking the foils", "Dropping toward the moon", "Reading the scope", "Holding the approach", "Checking the hull"],
        "duration": ["Flew for {d}", "Approached in {d}"],
        "idle": "foils locked",
        "working": "on approach",
        "welcome": "Rebel: one pass, make it count.",
        "persona": "You sound like a pilot on a short run, plain and steady, with at most one image of a ship, a moon, or open foils per reply. You do not name a film, and you do not quote one.",
        "err_status": "abort the run",
        "err_quote": "Pull up. The check failed.",
        "ok_status": "clear",
        "ok_quote": "The run is clear.",
        "palette": {"o": "#E07A3D", "m": "#C4B49A", "f": "#A89880", "r": "#E06B5A"},
        "frames": [REBEL_CLOSED, REBEL_CLOSED, REBEL_OPEN, REBEL_OPEN],
        "err_frame": REBEL_ERR,
    },
    {
        "id": "dune",
        "name": "Dune",
        "emoji": "🏜️",
        "tagline": "A sealed suit on the ridge",
        "universe": "Dune",
        "description": "A stillsuit stands on a dune. A worm sign breaks the sand, and the ridge splits when a check fails.",
        "tags": ["dune", "desert"],
        "shader": "glow",
        "banner": ["  /\\/\\/\\  ", " |  ||  | ", " /______\\ "],
        "colors": {"bg": "#1A1208", "fg": "#F3E6C8", "accent": "#D4A054", "sec": "#8C9A7B", "muted": "#B7A48A", "red": "#D47858", "green": "#A3B87A", "yellow": "#E0C080", "blue": "#7E98A8", "purple": "#C4A888", "cyan": "#8FB0A0"},
        "quotes": ["Keep an uneven step.", "The spice is in the diff.", "Water is scarce. So is a clear name.", "The ridge is quiet.", "A stillsuit wastes nothing.", "The desert keeps the long files."],
        "spinner": ["Sealing the suit", "Crossing the ridge", "Watching the sand", "Saving the moisture", "Reading the wind"],
        "duration": ["Crossed for {d}", "Walked for {d}"],
        "idle": "suit sealed",
        "working": "crossing the dune",
        "welcome": "Dune: the suit is sealed.",
        "persona": "You speak spare and dry, with at most one image of sand, a suit, or a sign in the dune per reply. You do not claim a name from the book, and you do not quote it.",
        "err_status": "suit breach",
        "err_quote": "Stop. The check failed.",
        "ok_status": "sealed",
        "ok_quote": "The crossing holds.",
        "palette": {"s": "#D4A054", "d": "#8A5A2A", "u": "#8C9A7B", "v": "#1A1208", "w": "#F3E6C8"},
        "frames": [DUNE_1, DUNE_1, DUNE_1, DUNE_4],
        "err_frame": DUNE_ERR,
    },
    {
        "id": "monolith",
        "name": "Monolith",
        "emoji": "🔴",
        "tagline": "A black slab and one red eye",
        "universe": "2001",
        "description": "A black slab stands in a white room on the right. One red eye pulses.",
        "tags": ["2001", "monolith"],
        "shader": "crt",
        "banner": ["  ______  ", " |  **  | ", " |______| "],
        "colors": {"bg": "#0A0A0A", "fg": "#E8E8E8", "accent": "#FF4D4D", "sec": "#9A9A9A", "muted": "#8A8A8A", "red": "#FF4D4D", "green": "#7DCEA0", "yellow": "#E6C36A", "blue": "#8AB4D4", "purple": "#C0C0C0", "cyan": "#A8D0D0"},
        "quotes": ["The slab does not explain itself.", "One red eye. It sees the build.", "The room is white. The left side is black.", "Wait. Then look again.", "The signal is a single point.", "Silence is also data."],
        "spinner": ["Watching the slab", "Holding still", "Reading the signal", "Opening the eye", "Waiting in the white room"],
        "duration": ["Watched for {d}", "Held for {d}"],
        "idle": "eye open",
        "working": "watching",
        "welcome": "Monolith: the eye is open.",
        "persona": "You speak in short, cold sentences, with at most one image of a black slab, a white room, or a red eye per reply. You do not name the film, and you do not quote it.",
        "err_status": "eye wide",
        "err_quote": "The signal broke.",
        "ok_status": "steady",
        "ok_quote": "The signal holds.",
        "palette": {"w": "#E8E8E8", "k": "#0A0A0A", "r": "#FF4D4D", "R": "#FFB4B4"},
        "frames": [monolith("r"), monolith("R"), monolith("r"), monolith("R")],
        "err_frame": monolith("R"),
    },
    {
        "id": "jungle",
        "name": "Jungle",
        "emoji": "🌿",
        "tagline": "Fireflies under a dark canopy",
        "universe": "Night jungle",
        "description": "A dark canopy on the right, moss underfoot, and amber fireflies that change places.",
        "tags": ["jungle", "forest", "night"],
        "shader": "fireflies",
        "banner": ["  /\\/\\    ", " |||||    ", "  \\__/    "],
        "colors": {"bg": "#0C1410", "fg": "#E7F2E4", "accent": "#E6B15A", "sec": "#A3C48A", "muted": "#9BB0A0", "red": "#E07A6A", "green": "#8FCB8A", "yellow": "#E6C36A", "blue": "#7EAEA8", "purple": "#C4B0D4", "cyan": "#8FD0C0"},
        "quotes": ["The canopy keeps its own hours.", "A firefly is a small lamp.", "Moss takes the long path.", "Step over the root.", "The amber light moves.", "Leave the trail where you found it."],
        "spinner": ["Foraging", "Prowling", "Swinging", "Listening to the leaves", "Following the amber light"],
        "duration": ["Wandered for {d}", "Settled in {d}"],
        "idle": "canopy quiet",
        "working": "moving through leaves",
        "welcome": "Jungle: the fireflies are out.",
        "persona": "You speak quietly, with at most one image of leaves, moss, or a firefly per reply. You do not claim to be an animal or a guide from a film, and you do not quote one.",
        "err_status": "path lost",
        "err_quote": "Stop. The marker failed.",
        "ok_status": "trail clear",
        "ok_quote": "The path holds.",
        "palette": {"l": "#1E4A32", "t": "#6B4423", "m": "#3E5A40", "a": "#E6B15A", "f": "#F6E27A", "r": "#E07A6A"},
        "frames": [jungle("a."), jungle(".f"), jungle("f."), jungle("a.")],
        "err_frame": jungle_error(),
    },
    {
        "id": "great-wave",
        "name": "Great Wave",
        "emoji": "🌊",
        "glyph": "∿",
        "tagline": "Under the curl",
        "universe": "The Great Wave",
        "description": "A public-domain print of the Great Wave, graded dark, with a small original curl beside the card.",
        "presentation": "window",
        "tags": ["hokusai", "sea", "print"],
        "shader": "glow",
        "banner": ["  /\\/\\/\\  ", " /~~~~~~\\ ", "  \\____/  "],
        "colors": {"bg": "#07141C", "fg": "#F3E6D0", "accent": "#7EB4D6", "sec": "#E4D2A8", "muted": "#8AA0AE", "red": "#D4786A", "green": "#7DCEA0", "yellow": "#E6C36A", "blue": "#2E6FA3", "purple": "#C4B0D4", "cyan": "#8FD0D0"},
        "quotes": ["The curl holds the boats.", "Foam on the lip, then the drop.", "The mountain is a small mark.", "The oars stay in the water.", "A dark sky, and the wave is the light.", "Count the boats, then the lines."],
        "spinner": ["Reading the swell", "Holding the oar", "Watching the curl", "Counting the boats", "Waiting on the tide"],
        "duration": ["Held for {d}", "Crossed in {d}"],
        "idle": "on the water",
        "activities": ["on the water", "under the curl"],
        "working": "holding the oar",
        "welcome": "Great Wave: the curl is up.",
        "persona": "You speak like someone in a small boat under a large wave, short and plain, with at most one image of foam, an oar, or a distant mountain per reply. You do not claim to be a figure in a print, and you do not quote one.",
        "err_status": "the boat took water",
        "err_quote": "the boat took water",
        "ok_status": "the line holds",
        "ok_quote": "the line holds",
        "palette": {"B": "#143A66"},
        "frames": ["." * 20] * 12,
        "err_frame": ["." * 20] * 12,
    },
]


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "pack"
    for spec in THEMES:
        doc = document(spec)
        folder = root / spec["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "theme.json").write_text(json.dumps(doc, indent=2) + "\n")
        print(spec["id"])


if __name__ == "__main__":
    main()
