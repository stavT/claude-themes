import io
import json
from pathlib import Path

from themes_cli.assets import SHADER_FOR, shader_source
from themes_cli.install import install, uninstall
from themes_cli.mood import apply_mood, is_check_command
from themes_cli.statusline import apply_launch, apply_project, main, render_banner
from themes_cli.switch import use_theme
from themes_cli.theme import pack_dir
from themes_cli.turn import message_for


def test_banner_full_is_taller_than_compact():
    theme = json.loads((pack_dir() / "spock" / "theme.json").read_text())
    full = render_banner(theme, "full", now=0)
    compact = render_banner(theme, "compact", now=0)
    assert render_banner(theme, "minimal", now=0) == ""
    assert "▀" in full
    assert "Science on the bridge" in full
    assert "Science on the bridge" not in compact
    assert full.count("\n") >= compact.count("\n")
    assert render_banner(theme, "full", now=0.3) != full
    settled = render_banner(theme, "full", now=100, banner_at=0)
    assert settled == render_banner(theme, "full", now=3 / 4, banner_at=None)
    assert settled != full
    import re
    sample = re.sub(r"\033\[[0-9;]*m", "", compact.split("\n")[0])
    assert len(sample) <= 48


def test_check_commands_and_mood_file(tmp_path: Path):
    home = tmp_path / "home"
    assert is_check_command("pytest -q")
    assert not is_check_command("ls -la")
    assert apply_mood("proud", {"tool_input": {"command": "ls"}}, home) is False
    assert not (home / ".themes" / "mood.json").exists()
    assert apply_mood("angry", {"tool_input": {"command": "npm test"}}, home) is True
    mood = json.loads((home / ".themes" / "mood.json").read_text())
    assert mood["mood"] == "angry"
    assert mood["phrase"]


def test_project_file_overrides_the_status_theme(tmp_path: Path):
    home = tmp_path / "home"
    theme = json.loads((pack_dir() / "jungle" / "theme.json").read_text())
    dest = home / ".ambiance" / "themes" / "jungle"
    dest.mkdir(parents=True)
    (dest / "theme.json").write_text(json.dumps(theme))
    shown = apply_project(
        {"emoji": "🖖", "name": "Spock", "idle": "logic is intact", "accent": "#111111", "secondary": "#222222"},
        {"id": "jungle", "label": "north-trail", "banner": "compact"},
        home,
    )
    assert shown["name"] == "Jungle"
    assert shown["session"] == "north-trail"
    assert shown["banner"] == "compact"
    assert shown["idle"] == "canopy quiet"
    assert "chrome" not in shown


def test_claude_theme_fills_in_when_the_project_file_is_absent(tmp_path: Path, monkeypatch):
    home = tmp_path / "home"
    theme = json.loads((pack_dir() / "spock" / "theme.json").read_text())
    dest = home / ".ambiance" / "themes" / "spock"
    dest.mkdir(parents=True)
    (dest / "theme.json").write_text(json.dumps(theme))
    monkeypatch.setenv("CLAUDE_THEME", "spock")
    shown = apply_launch({"emoji": "🌿", "name": "Jungle", "idle": "canopy quiet"}, home)
    assert shown["name"] == "Spock"
    assert shown["chrome"] == "window"
    jungle = json.loads((pack_dir() / "jungle" / "theme.json").read_text())
    (home / ".ambiance" / "themes" / "jungle").mkdir(parents=True)
    (home / ".ambiance" / "themes" / "jungle" / "theme.json").write_text(json.dumps(jungle))
    kept = apply_project(shown, {"id": "jungle"}, home)
    assert kept["name"] == "Jungle"
    assert "chrome" not in kept


def test_stop_hook_prints_a_line_and_does_not_loop(tmp_path: Path):
    home = tmp_path / "home"
    state = home / ".themes"
    state.mkdir(parents=True)
    (state / "active.json").write_text(json.dumps({"emoji": "🌿", "name": "Jungle", "id": "jungle"}))
    assert message_for({}, home).startswith("🌿")
    assert message_for({"stop_hook_active": True}, home) is None


def test_use_installs_shader_backup_and_leaves_persona_off(tmp_path: Path):
    home = tmp_path / "home"
    ghostty = home / ".config" / "ghostty"
    ghostty.mkdir(parents=True)
    (ghostty / "config").write_text("font = menlo\n")
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text(json.dumps({"keep": True}))
    assert use_theme(home, pack_dir(), "jungle", io.StringIO(), False) == 0
    config = (ghostty / "config").read_text()
    assert "theme = jungle" in config
    assert "custom-shader" in config
    assert (home / ".themes" / "shaders" / "jungle.glsl").read_text().startswith("void mainImage")
    assert "background-image" in config
    saved = json.loads(settings.read_text())
    assert saved["keep"] is True
    assert saved["spinnerVerbs"]["verbs"][0] == "Foraging"
    assert "outputStyle" not in saved
    assert list(settings.parent.glob("settings.json.themes-bak.*"))
    assert (home / ".themes" / "terminals" / "terminal" / "jungle.terminal").is_file()
    active = json.loads((home / ".themes" / "active.json").read_text())
    assert active["banner"] == "full"


def test_uninstall_restores_the_first_backup(tmp_path: Path):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text(json.dumps({"keep": True}))
    pack = tmp_path / "pack" / "spock"
    pack.mkdir(parents=True)
    (pack / "theme.json").write_text((pack_dir() / "spock" / "theme.json").read_text())
    assert install(home, pack.parent, probe=lambda: "ambiance") == 0
    assert uninstall(home) == 0
    restored = json.loads(settings.read_text())
    assert restored == {"keep": True}
    assert not (home / ".themes").exists()


def test_every_theme_has_a_shader():
    for theme_id, name in SHADER_FOR.items():
        source = shader_source(theme_id)
        assert source is not None
        text = source.read_text()
        assert "void mainImage" in text
        assert text.count("{") == text.count("}")
        assert source.name == f"{name}.glsl"


def test_statusline_shows_session_suffix(tmp_path: Path, monkeypatch, capsys):
    home = tmp_path / "home"
    state = home / ".themes" / "active.json"
    state.parent.mkdir(parents=True)
    state.write_text(
        json.dumps(
            {
                "emoji": "🖖",
                "name": "Spock",
                "idle": "logic is intact",
                "accent": "#7EB6D9",
                "secondary": "#C4A574",
                "muted": "#7A8BA3",
                "foreground": "#D6E4F0",
                "banner": "minimal",
            }
        )
    )
    monkeypatch.setenv("THEMES_STATE", str(state))
    monkeypatch.setattr("sys.stdin", io.StringIO('{"session_id": "abcd1234"}'))
    assert main() == 0
    assert "1234" in capsys.readouterr().out
