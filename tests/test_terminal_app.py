import json
import plistlib
import subprocess
from io import StringIO

from themes_cli.install import uninstall
from themes_cli.switch import use_theme
from themes_cli.terminal_plist import decode_color, decode_string, verify_profile
from themes_cli.theme import load_pack, pack_dir


def test_terminal_app_profile_is_written_and_restored(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    state = {
        "plist": {
            "Default Window Settings": "Pro",
            "Startup Window Settings": "Pro",
            "Window Settings": {"Pro": {"name": "Pro", "type": "Window Settings"}},
        }
    }
    calls = []

    def fake(argv):
        calls.append(list(argv))
        if argv[:3] == ["defaults", "export", "com.apple.Terminal"]:
            text = plistlib.dumps(state["plist"], fmt=plistlib.FMT_XML).decode()
            return subprocess.CompletedProcess(argv, 0, stdout=text, stderr="")
        if argv[:3] == ["defaults", "import", "com.apple.Terminal"]:
            state["plist"] = plistlib.loads(open(argv[3], "rb").read())
            return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")
        if argv[0] == "osascript":
            return subprocess.CompletedProcess(argv, 0, stdout="true\n", stderr="")
        return subprocess.CompletedProcess(argv, 1, stdout="", stderr="unexpected")

    monkeypatch.setenv("TERM_PROGRAM", "Apple_Terminal")
    monkeypatch.setattr("themes_cli.terminal_app.run_command", fake)
    stdout = StringIO()
    assert use_theme(home, pack_dir(), "spock", stdout, False) == 0, stdout.getvalue()
    text = stdout.getvalue()
    assert 'Terminal.app profile "Claude · Spock" is now the default.' in text
    profile = state["plist"]["Window Settings"]["Claude · Spock"]
    assert profile["type"] == "Window Settings"
    assert profile["FontHeightSpacing"] == 1.0
    assert profile["FontWidthSpacing"] == 1.0
    assert profile["FontAntialias"] is True
    assert "TextBoldColor" in profile
    assert "BoldTextColor" not in profile
    red, green, blue, _alpha = decode_color(profile["BackgroundColor"])
    assert abs(red - 0x0B / 255) < 1 / 255
    assert abs(green - 0x10 / 255) < 1 / 255
    assert abs(blue - 0x20 / 255) < 1 / 255
    assert decode_string(profile["BackgroundImagePath"]).endswith("spock-terminal.jpg")
    assert state["plist"]["Default Window Settings"] == "Claude · Spock"
    assert state["plist"]["Startup Window Settings"] == "Claude · Spock"
    theme = next(item for item in load_pack(pack_dir()) if item.id == "spock")
    image = home / ".themes" / "wallpapers" / "spock-terminal.jpg"
    verify_profile(state["plist"], theme, image)
    switched = [call for call in calls if call[0] == "osascript" and "current settings" in call[-1]]
    assert switched and "Claude · Spock" in switched[0][-1]
    saved = json.loads((home / ".themes" / "terminal-app.json").read_text())
    assert saved["Default Window Settings"] == "Pro"
    calls.clear()
    assert uninstall(home) == 0
    assert state["plist"]["Default Window Settings"] == "Pro"
    assert state["plist"]["Startup Window Settings"] == "Pro"
    assert "Claude · Spock" not in state["plist"]["Window Settings"]


def test_restore_command_reports_the_saved_profile(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    (home / ".themes").mkdir(parents=True)
    original = {
        "Default Window Settings": "Pro",
        "Startup Window Settings": "Pro",
        "Window Settings": {"Pro": {"name": "Pro"}},
    }
    (home / ".themes" / "terminal-app.plist").write_bytes(plistlib.dumps(original))
    state = {"plist": {"Default Window Settings": "Claude · Spock", "Startup Window Settings": "Claude · Spock", "Window Settings": {}}}

    def fake(argv):
        if argv[:3] == ["defaults", "export", "com.apple.Terminal"]:
            return subprocess.CompletedProcess(argv, 0, stdout=plistlib.dumps(state["plist"], fmt=plistlib.FMT_XML).decode(), stderr="")
        if argv[:3] == ["defaults", "import", "com.apple.Terminal"]:
            state["plist"] = plistlib.loads(open(argv[3], "rb").read())
            return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")
        return subprocess.CompletedProcess(argv, 1, stdout="", stderr="unexpected")

    monkeypatch.setattr("themes_cli.terminal_app.run_command", fake)
    from themes_cli.cli import main

    assert main(["--home", str(home), "restore"]) == 0
    assert "Pro" in capsys.readouterr().out
    assert state["plist"]["Default Window Settings"] == "Pro"
