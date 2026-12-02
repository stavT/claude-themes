import json
from pathlib import Path

from themes_cli.switch import use_theme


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
    return tmp_path / "pack"


def test_use_writes_active_assign_and_ghostty(tmp_path: Path):
    home = tmp_path / "home"
    ghostty = home / ".config" / "ghostty"
    ghostty.mkdir(parents=True)
    (ghostty / "config").write_text("font = menlo\n")
    session = home / ".ambiance" / "sessions"
    session.mkdir(parents=True)
    (session / "abc.json").write_text("{}")
    code = use_theme(home, _pack(tmp_path), "spock", stdout=__import__("io").StringIO(), is_tty=False)
    assert code == 0
    active = json.loads((home / ".themes" / "active.json").read_text())
    assert active["id"] == "spock"
    assert active["idle"] == "logic is intact"
    assign = json.loads((home / ".ambiance" / "assign" / "abc.json").read_text())
    assert assign["theme"] == "spock"
    assert "theme = spock" in (ghostty / "config").read_text()
    settings = json.loads((home / ".claude" / "settings.json").read_text())
    assert settings["theme"] == "custom:spock"


def test_unknown_id_exits_1(tmp_path: Path, capsys):
    empty = tmp_path / "empty"
    empty.mkdir()
    assert use_theme(tmp_path / "home", empty, "spock", stdout=__import__("io").StringIO(), is_tty=False) == 1
