import json
from pathlib import Path

from themes_cli.theme import failing_contrast, load_theme


def _write(tmp_path: Path, background: str, foreground: str) -> Path:
    doc = {
        "id": "fixture",
        "name": "Fixture",
        "emoji": "🖖",
        "tagline": "Fixture tagline here",
        "colors": {"accent": foreground, "secondary": foreground, "muted": foreground},
        "terminal": {
            "background": background,
            "foreground": foreground,
            "red": foreground,
            "green": foreground,
            "yellow": foreground,
        },
    }
    path = tmp_path / "theme.json"
    path.write_text(json.dumps(doc))
    return path


def test_dark_pair_passes(tmp_path: Path):
    theme = load_theme(_write(tmp_path, "#0B1020", "#D6E4F0"))
    assert theme.id == "fixture"
    assert failing_contrast(theme) == []


def test_low_contrast_is_named(tmp_path: Path):
    theme = load_theme(_write(tmp_path, "#111111", "#222222"))
    names = [item[0] for item in failing_contrast(theme)]
    assert "foreground" in names
