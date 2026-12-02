import json
import os
import subprocess
import sys
from io import StringIO
from pathlib import Path

from themes_cli.switch import use_theme
from themes_cli.theme import pack_dir


def test_use_without_prior_install_writes_the_theme_file(tmp_path: Path):
    home = tmp_path / "home"
    home.mkdir()
    stdout = StringIO()
    code = use_theme(home, pack_dir(), "spock", stdout, is_tty=False)
    assert code == 0
    theme_path = home / ".claude" / "themes" / "spock.json"
    assert theme_path.is_file()
    settings = json.loads((home / ".claude" / "settings.json").read_text())
    assert settings["theme"] == "custom:spock"
    assert ".themes/statusline" in settings["statusLine"]["command"]
    assert (home / ".themes" / "statusline").is_file()
    text = stdout.getvalue()
    assert "Theme switched to spock." in text
    assert "Restart Claude Code to see colors/status line." in text
    assert "open " in text and "spock.terminal" in text


def test_plugin_script_on_a_fresh_home(tmp_path: Path):
    home = tmp_path / "home"
    home.mkdir()
    script = Path(__file__).resolve().parents[1] / "plugins" / "themes" / "scripts" / "theme_set.py"
    env = os.environ.copy()
    env["THEMES_HOME"] = str(home)
    result = subprocess.run(
        [sys.executable, str(script), "spock"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert (home / ".claude" / "themes" / "spock.json").is_file()
    settings = json.loads((home / ".claude" / "settings.json").read_text())
    assert settings["theme"] == "custom:spock"
    assert "Restart Claude Code to see colors/status line." in result.stdout
