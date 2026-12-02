"""Quadcopter for the Drone theme.

Sampled from docs/art/drone.png. The outer background is removed and the
sprite is nearest-downsampled. No pixels are drawn by hand.
"""

from pathlib import Path

from raster_mascot import load_sprite

ROOT = Path(__file__).resolve().parents[1]


def quadcopter():
    return load_sprite(ROOT / "docs/art/drone.png")
