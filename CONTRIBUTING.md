# Contributing

Themes and the CLI are original work. Do not add logos, film stills, official sounds, or lines copied from a show or book.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
python scripts/validate_plugin.py
python scripts/check_shaders.py
```

Runtime code stays in the Python standard library. Pillow is only for painting wallpapers and the gallery.

## A new theme

1. Add the theme to `scripts/build_pack.py` and `scripts/paint_wallpapers.py`.
2. Add a shader under `shaders/` and map the id in `src/themes_cli/assets.py`.
3. Keep foreground, accent, secondary, muted, red, green, and yellow at 4.5:1 or better against the background.
4. Put the subject of the wallpaper on the right. The left 40% of the width stays under 0.06 mean relative luminance.
5. Run `python scripts/build_pack.py`, `python scripts/paint_wallpapers.py`, and `python scripts/render_gallery.py`.

Install and use tests must pass a temporary `--home`. Do not point them at a real home directory.

Persona text ships inside `theme.json` and stays off unless someone runs `themes persona enable`.
