import json
import stat
from pathlib import Path

from themes_cli.install import install


def _pack(tmp_path: Path) -> Path:
    terminal = {
        "background": "#0B1020",
        "foreground": "#D6E4F0",
        "cursorColor": "#7EB6D9",
        "selectionBackground": "#243549",
        "black": "#1B2131",
        "red": "#E06B6B",
        "green": "#7DCEA0",
        "yellow": "#E6C36A",
        "blue": "#7EB6D9",
        "purple": "#B7A4E0",
        "cyan": "#8FD0D0",
        "white": "#D6E4F0",
        "brightBlack": "#6B6F79",
        "brightRed": "#EB9F9F",
        "brightGreen": "#AADFC1",
        "brightYellow": "#EFD89E",
        "brightBlue": "#ABD0E6",
        "brightPurple": "#D0C4EB",
        "brightCyan": "#B6E0E0",
        "brightWhite": "#FFFFFF",
    }
    doc = {
        "id": "spock",
        "name": "Spock",
        "emoji": "🖖",
        "tagline": "Logic in a dark console",
        "colors": {"accent": "#7EB6D9", "secondary": "#C4A574", "muted": "#7A8BA3"},
        "status": {"idle": "logic is intact", "working": "computing"},
        "terminal": terminal,
    }
    folder = tmp_path / "pack" / "spock"
    folder.mkdir(parents=True)
    (folder / "theme.json").write_text(json.dumps(doc))
    (folder / "assets").mkdir()
    return tmp_path / "pack"


def test_install_preserves_key_and_backs_up_once(tmp_path: Path, capsys):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text(json.dumps({"keep": True}))
    pack = _pack(tmp_path)
    assert install(home, pack, probe=lambda: None) == 0
    saved = json.loads(settings.read_text())
    assert saved["keep"] is True
    assert ".themes/statusline" in saved["statusLine"]["command"]
    backup = home / ".claude" / "settings.json.themes-bak"
    first = backup.read_text()
    assert "keep" in first
    assert install(home, pack, probe=lambda: None) == 0
    assert backup.read_text() == first
    assert (home / ".claude" / "themes" / "spock.json").is_file()
    script = home / ".themes" / "statusline"
    assert script.stat().st_mode & stat.S_IXUSR
    assert script.read_text().startswith("#!/usr/bin/env python3")
    output = capsys.readouterr().out
    assert "plugin install" not in output
    assert "sytem643" not in output


def test_broken_settings_writes_nothing(tmp_path: Path):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text("{")
    assert install(home, _pack(tmp_path), probe=lambda: "ambiance") == 2
    assert not (home / ".claude" / "themes").exists()
    assert settings.read_text() == "{"


def test_foreign_status_line_is_left_alone(tmp_path: Path):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text(json.dumps({"statusLine": {"type": "command", "command": "other"}}))
    assert install(home, _pack(tmp_path), probe=lambda: "ambiance") == 0
    saved = json.loads(settings.read_text())
    assert saved["statusLine"]["command"] == "other"
