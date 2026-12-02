"""Preview text must resolve to a real glyph, never .notdef."""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render_window import ASTERISK, EMOJI_PATH, FONT_PATH, SALUTE, SYMBOL_PATH, WAVE, WAVE_PATH, font_path

SAMPLES = (
    "Claude · Spock — ~/projects/my-app",
    f"{ASTERISK} Claude Code",
    "~/projects/my-app",
    "› fix the login bug",
    f"{ASTERISK} Computing the odds…",
    "SPOCK · Science on the bridge",
    "“The conclusion follows from the data.”",
    "/theme:set to switch · hide",
    f"{SALUTE} Spock · on the bridge",
    f"{SALUTE} Spock · the hypothesis failed",
    f"{SALUTE} Spock · logic prevails",
    "? for shortcuts",
    "GREAT WAVE · Under the curl",
    "“The curl holds the boats.”",
    f"{WAVE} Great Wave · on the water",
    f"{WAVE} Great Wave · the boat took water",
    f"{WAVE} Great Wave · the line holds",
    f"{WAVE} Great Wave",
)


def _cmap(path):
    font = TTFont(path)
    covered = {}
    for table in font["cmap"].tables:
        covered.update(table.cmap)
    return covered


def test_every_preview_character_has_a_glyph():
    caches = {}
    for sample in SAMPLES:
        for char in sample:
            path = font_path(char)
            cmap = caches.setdefault(path, _cmap(path))
            glyph = cmap.get(ord(char))
            assert glyph and glyph != ".notdef", f"{char!r} missing from {path.name}"
    assert font_path(ASTERISK) == SYMBOL_PATH
    assert font_path(SALUTE) == EMOJI_PATH
    assert font_path(WAVE) == WAVE_PATH
    assert font_path("S") == FONT_PATH
