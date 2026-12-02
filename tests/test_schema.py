import json
from pathlib import Path

from themes_cli.theme import load_pack, pack_dir

ROOT = Path(__file__).resolve().parents[1]


def test_theme_documents_match_the_schema_required_keys():
    schema = json.loads((ROOT / "docs" / "theme.schema.json").read_text())
    required = schema["required"]
    for theme in load_pack(pack_dir()):
        for key in required:
            assert key in theme.raw
        assert "sounds" not in theme.raw
        assert theme.raw["wallpapers"][0]["file"] == "assets/wallpaper.jpg"
        assert (pack_dir() / theme.id / theme.raw["wallpapers"][0]["file"]).is_file()
