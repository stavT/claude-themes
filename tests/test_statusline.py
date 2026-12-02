import json
import subprocess
from pathlib import Path

from themes_cli.statusline import git_branch, render_line, session_bits, visible_width


ACTIVE = {
    "emoji": "🖖",
    "name": "Spock",
    "idle": "logic is intact",
    "accent": "#7EB6D9",
    "secondary": "#C4A574",
    "muted": "#7A8BA3",
    "foreground": "#D6E4F0",
}


def test_visible_width_counts_spock_emoji_as_two():
    assert visible_width("🖖") == 2


def test_render_includes_segments_and_drops_tail():
    line = render_line(ACTIVE, "/work/themes", "main", 12, None)
    assert "Spock" in line
    assert "logic is intact" in line
    assert "themes" in line
    assert "main" in line
    assert "12%" in line
    narrow = render_line(ACTIVE, "/work/supercalifragilistic", "main", 12, 20)
    assert "Spock" in narrow
    assert "supercalifragilistic" not in narrow
    assert "12%" not in narrow


def test_rich_line_paints_a_mood_pill_and_a_nerd_fallback(monkeypatch):
    plain = render_line(ACTIVE, "/work/themes", "main", 12, None)
    assert "·" in plain
    assert "\ue0a0" not in plain
    proud = render_line(
        {**ACTIVE, "glyph": "✦", "model": "Opus", "moodMark": "✓", "moodName": "proud", "session": "bridge", "muted": "#7A8BA3"},
        "/work/themes",
        "main",
        12,
        None,
    )
    assert "✦" in proud and "Opus" in proud and "bridge" in proud
    assert "48;2;125;206;160" in proud
    assert " Spock " in proud
    angry = render_line({**ACTIVE, "moodMark": "✗", "moodName": "angry", "idle": "The hypothesis does not hold."}, None, None, None, None)
    assert "48;2;230;195;106" in angry
    from themes_cli.color import contrast
    from themes_cli.statusline import ANGRY_BG, ANGRY_FG, PROUD_BG, PROUD_FG

    assert contrast(PROUD_FG, PROUD_BG) >= 4.5
    assert contrast(ANGRY_FG, ANGRY_BG) >= 4.5
    monkeypatch.setenv("THEMES_NERD", "1")
    nerd = render_line(ACTIVE, "/work/themes", "main", 12, None)
    assert "\ue0a0" in nerd
    assert "\uf07b" in nerd
    assert "\ue0b6" in nerd and "\ue0b4" in nerd


def test_window_footer_fits_eighty_columns():
    import re

    shown = {**ACTIVE, "chrome": "window", "activities": ["at the science station"], "idle": "on the bridge"}
    for columns in (40, 80, 200, None):
        line = render_line(shown, "/work/themes", "main", 12, columns)
        plain = re.sub(r"\033\[[0-9;]*m", "", line)
        assert visible_width(plain) <= 80
        assert "Spock" in plain
        assert "\n" not in line


def test_window_footer_is_a_plain_activity_line():
    shown = {**ACTIVE, "chrome": "window", "activities": ["on the bridge", "at the science station"], "idle": "on the bridge"}
    line = render_line(shown, "/work/themes", "main", 12, 80)
    assert "🖖" in line
    assert "on the bridge" in line or "at the science station" in line
    assert "themes" not in line
    assert "48;2;" not in line
    failed = render_line({**shown, "moodName": "angry", "idle": "the hypothesis failed"}, None, None, None, 80)
    assert "the hypothesis failed" in failed
    assert "38;2;230;195;106" in failed
    passed = render_line({**shown, "moodName": "proud", "idle": "logic prevails"}, None, None, None, 80)
    assert "logic prevails" in passed
    assert "38;2;125;206;160" in passed


def test_session_bits_cursor_and_claude_shapes():
    directory, percent = session_bits({"workspace": {"current_dir": "/work/themes"}, "context_window": {"used_percentage": 12.2}})
    assert directory == "/work/themes"
    assert percent == 12
    directory, percent = session_bits({"cwd": "/work/themes", "context_window": {"used_percentage": None}})
    assert directory == "/work/themes"
    assert percent is None


def test_git_branch_of_a_repo(tmp_path: Path):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "checkout", "-b", "bridge"], cwd=tmp_path, check=True, capture_output=True)
    assert git_branch(str(tmp_path)) == "bridge"


def test_main_non_json_stdin_prints_idle(tmp_path: Path, monkeypatch, capsys):
    state = tmp_path / "active.json"
    state.write_text(json.dumps(ACTIVE))
    monkeypatch.setenv("THEMES_STATE", str(state))
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO("nope"))
    from themes_cli.statusline import main

    assert main() == 0
    assert "logic is intact" in capsys.readouterr().out
