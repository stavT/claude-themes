"""X-wing for the Rebel theme.

Sampled from docs/art/rebel-xwing.png. The outer background is removed and
the sprite is nearest-downsampled. No pixels are drawn by hand.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
Lucasfilm or Disney.
"""

from pathlib import Path

from raster_mascot import load_sprite

ROOT = Path(__file__).resolve().parents[1]


def fighter(max_w: int = 64, max_h: int = 40):
    return load_sprite(ROOT / "docs/art/rebel-xwing.png", max_w=max_w, max_h=max_h)
