"""Sandworm for the Dune theme.

Sampled from docs/art/dune-worm.png. The outer background is removed and the
sprite is nearest-downsampled. No pixels are drawn by hand.

This is an unofficial fan tribute. It is not affiliated with or endorsed by
the rights holders of Dune.
"""

from pathlib import Path

from raster_mascot import load_sprite

ROOT = Path(__file__).resolve().parents[1]


def worm(max_w: int = 64, max_h: int = 40):
    return load_sprite(ROOT / "docs/art/dune-worm.png", max_w=max_w, max_h=max_h)
