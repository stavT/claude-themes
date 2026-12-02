"""Apply a Terminal.app profile when the shell is Terminal.app."""

import json
import os
import subprocess
from pathlib import Path

BACKUP_NAME = "terminal-app.json"
_KEYS = ("Default Window Settings", "Startup Window Settings")


def run_command(argv: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(argv, capture_output=True, text=True)


def profile_name(theme_name: str) -> str:
    return f"Claude · {theme_name}"


def _read_setting(key: str, run) -> str | None:
    try:
        result = run(["defaults", "read", "com.apple.Terminal", key])
    except OSError:
        return None
    if result.returncode != 0:
        return None
    value = result.stdout.strip()
    return value or None


def apply_terminal_app(home: Path, theme_name: str, terminal_file: Path, run=None) -> bool:
    run = run_command if run is None else run
    if os.environ.get("TERM_PROGRAM") != "Apple_Terminal":
        return False
    if not terminal_file.is_file():
        return False
    backup = home / ".themes" / BACKUP_NAME
    if not backup.is_file():
        saved = {key: _read_setting(key, run) for key in _KEYS}
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_text(json.dumps(saved, indent=2) + "\n")
    try:
        run(["open", str(terminal_file)])
        for key in _KEYS:
            run(["defaults", "write", "com.apple.Terminal", key, "-string", profile_name(theme_name)])
    except OSError:
        return False
    return True


def restore_terminal_app(home: Path, run=None) -> None:
    run = run_command if run is None else run
    backup = home / ".themes" / BACKUP_NAME
    if not backup.is_file():
        return
    try:
        saved = json.loads(backup.read_text())
    except json.JSONDecodeError:
        return
    if not isinstance(saved, dict):
        return
    for key in _KEYS:
        value = saved.get(key)
        try:
            if value:
                run(["defaults", "write", "com.apple.Terminal", key, "-string", str(value)])
            else:
                run(["defaults", "delete", "com.apple.Terminal", key])
        except OSError:
            return
