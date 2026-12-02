"""Quadcopter for the Drone theme.

Sampled from docs/art/drone.png. The outer background is removed and the
sprite is nearest-downsampled. No pixels are drawn by hand.
"""

from pathlib import Path

from raster_mascot import load_sprite

ROOT = Path(__file__).resolve().parents[1]


def quadcopter(max_w: int = 64, max_h: int = 40):
    return load_sprite(ROOT / "docs/art/drone.png", max_w=max_w, max_h=max_h)
