import json
import subprocess
from io import StringIO

from themes_cli.switch import use_theme
from themes_cli.install import uninstall
from themes_cli.theme import pack_dir


def test_terminal_app_profile_is_imported_and_restored(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    calls = []

    def fake(argv):
        calls.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, stdout="Pro\n", stderr="")

    monkeypatch.setenv("TERM_PROGRAM", "Apple_Terminal")
    monkeypatch.setattr("themes_cli.terminal_app.run_command", fake)
    stdout = StringIO()
    assert use_theme(home, pack_dir(), "spock", stdout, False) == 0
    text = stdout.getvalue()
    assert "Open a new window to see it." in text
    assert 'Terminal.app profile "Claude · Spock" is now the default.' in text
    profile = (home / ".themes" / "terminals" / "terminal" / "spock.terminal").read_text()
    assert "<key>BackgroundColor</key>" in profile
    assert "<key>TextColor</key>" in profile
    assert "<key>BackgroundImagePath</key>" in profile
    assert "spock-terminal.jpg" in profile
    saved = json.loads((home / ".themes" / "terminal-app.json").read_text())
    assert saved["Default Window Settings"] == "Pro"
    assert saved["Startup Window Settings"] == "Pro"
    opened = [call for call in calls if call[0] == "open"]
    assert len(opened) == 1
    assert opened[0][1].endswith("spock.terminal")
    written = [call for call in calls if call[:3] == ["defaults", "write", "com.apple.Terminal"]]
    assert ["defaults", "write", "com.apple.Terminal", "Default Window Settings", "-string", "Claude · Spock"] in written
    assert ["defaults", "write", "com.apple.Terminal", "Startup Window Settings", "-string", "Claude · Spock"] in written
    calls.clear()
    assert uninstall(home) == 0
    restored = [call for call in calls if call[:3] == ["defaults", "write", "com.apple.Terminal"]]
    assert ["defaults", "write", "com.apple.Terminal", "Default Window Settings", "-string", "Pro"] in restored
    assert ["defaults", "write", "com.apple.Terminal", "Startup Window Settings", "-string", "Pro"] in restored
