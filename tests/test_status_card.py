import json
import os
import shutil
import subprocess
import sys
from io import StringIO
from pathlib import Path

from themes_cli.statusline import main
from themes_cli.switch import use_theme
from themes_cli.theme import pack_dir

ROOT = Path(__file__).resolve().parents[1]


def _cells(line: str) -> list[tuple[str, tuple[int, int, int] | None, tuple[int, int, int] | None]]:
    cells = []
    fg = bg = None
    index = 0
    while index < len(line):
        if line.startswith("\033[", index):
            end = line.find("m", index)
            parts = line[index + 2 : end].split(";")
            index = end + 1
            cursor = 0
            while cursor < len(parts):
                if parts[cursor] == "0":
                    fg = bg = None
                    cursor += 1
                elif parts[cursor] == "38" and cursor + 4 < len(parts) and parts[cursor + 1] == "2":
                    fg = tuple(int(part) for part in parts[cursor + 2 : cursor + 5])
                    cursor += 5
                elif parts[cursor] == "48" and cursor + 4 < len(parts) and parts[cursor + 1] == "2":
                    bg = tuple(int(part) for part in parts[cursor + 2 : cursor + 5])
                    cursor += 5
                else:
                    cursor += 1
            continue
        cells.append((line[index], fg, bg))
        index += 1
    return cells


def test_statusline_card_is_short_and_skips_transparent_backgrounds(tmp_path: Path, monkeypatch, capsys):
    home = tmp_path / "home"
    theme_path = home / ".ambiance" / "themes" / "spock" / "theme.json"
    theme_path.parent.mkdir(parents=True)
    shutil.copy(pack_dir() / "spock" / "theme.json", theme_path)
    theme = json.loads(theme_path.read_text())
    state = home / ".themes" / "active.json"
    state.parent.mkdir(parents=True)
    state.write_text(
        json.dumps(
            {
                "id": "spock",
                "emoji": "🖖",
                "name": "Spock",
                "idle": "on the bridge",
                "accent": "#7EB6D9",
                "secondary": "#C4A574",
                "muted": "#7A8BA3",
                "banner": "full",
                "bannerAt": 0,
                "chrome": "window",
            }
        )
    )
    monkeypatch.setenv("THEMES_STATE", str(state))
    monkeypatch.setenv("COLUMNS", "120")
    monkeypatch.setattr(
        "sys.stdin",
        __import__("io").StringIO('{"cwd": "/tmp/not-a-theme-repo", "model": {"display_name": "Opus"}}'),
    )
    assert main() == 0
    output = capsys.readouterr().out
    lines = output.splitlines()
    assert 1 <= len(lines) <= 8
    frame = theme["pixelArt"]["small"]["frames"][-1]
    width = len(frame[0])
    for row in range(0, len(frame), 2):
        parsed = _cells(lines[row // 2])
        upper = frame[row]
        lower = frame[row + 1] if row + 1 < len(frame) else ""
        for column in range(width):
            up = upper[column] if column < len(upper) else "."
            down = lower[column] if column < len(lower) else "."
            char, fg, bg = parsed[column]
            navy = (11, 16, 32)
            if down == ".":
                assert bg == navy
            if up == ".":
                assert fg == navy
            if up == "." and down == ".":
                assert char == "▀"
                assert fg == navy and bg == navy


def test_use_rewrites_a_stale_statusline_and_theme_file(tmp_path: Path):
    home = tmp_path / "home"
    home.mkdir()
    assert use_theme(home, pack_dir(), "spock", StringIO(), False) == 0
    status = home / ".themes" / "statusline"
    status.write_bytes(b"# stale 20-row statusline\n" * 30)
    claude = home / ".claude" / "themes" / "spock.json"
    claude.write_text('{"name": "stale"}\n')
    assert use_theme(home, pack_dir(), "spock", StringIO(), False) == 0
    source = Path(main.__code__.co_filename).read_bytes()
    assert status.read_bytes() == source
    assert b"# stale" not in status.read_bytes()
    assert json.loads(claude.read_text())["name"] == "Spock"


def test_vendored_install_resolves_vendor_pack(tmp_path: Path):
    home = tmp_path / "home"
    home.mkdir()
    vendor = ROOT / "plugins" / "themes" / "vendor"
    env = os.environ.copy()
    env.pop("THEMES_PACK", None)
    env.pop("THEMES_SHADERS", None)
    code = (
        "import sys\n"
        f"sys.path.insert(0, {str(vendor)!r})\n"
        "from themes_cli.install import install\n"
        "from themes_cli.theme import pack_dir\n"
        "from pathlib import Path\n"
        f"assert pack_dir() == Path({str(vendor / 'pack')!r})\n"
        f"raise SystemExit(install(Path({str(home)!r}), pack_dir()))\n"
    )
    result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert (home / ".themes" / "statusline").is_file()
    assert (home / ".claude" / "themes" / "spock.json").is_file()
