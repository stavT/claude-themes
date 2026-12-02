"""Write a Terminal.app profile into com.apple.Terminal and restore the previous one."""

import json
import os
import plistlib
import subprocess
import sys
import tempfile
from pathlib import Path

from themes_cli.terminal_plist import install_profile, profile_name, verify_profile
from themes_cli.theme import Theme

BACKUP_PLIST = "terminal-app.plist"
BACKUP_JSON = "terminal-app.json"
_DOMAIN = "com.apple.Terminal"


def run_command(argv: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(argv, capture_output=True, text=True)


def _export(run) -> dict:
    result = run(["defaults", "export", _DOMAIN, "-"])
    if result.returncode != 0 or not result.stdout.strip():
        detail = (result.stderr or result.stdout or "defaults export failed").strip()
        raise RuntimeError(f"Could not read Terminal preferences: {detail}")
    return plistlib.loads(result.stdout.encode())


def _import(plist: dict, run) -> None:
    handle = tempfile.NamedTemporaryFile(prefix="claude-themes-", suffix=".plist", delete=False)
    path = Path(handle.name)
    handle.close()
    try:
        path.write_bytes(plistlib.dumps(plist, fmt=plistlib.FMT_XML))
        result = run(["defaults", "import", _DOMAIN, str(path)])
    finally:
        path.unlink(missing_ok=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "defaults import failed").strip()
        raise RuntimeError(f"Could not write Terminal preferences: {detail}")


def _terminal_running(run) -> bool:
    try:
        result = run(
            [
                "osascript",
                "-e",
                'tell application "System Events" to (name of processes) contains "Terminal"',
            ]
        )
    except OSError:
        return False
    return result.returncode == 0 and result.stdout.strip() == "true"


def _switch_open_windows(name: str, run) -> None:
    if not _terminal_running(run):
        return
    script = f'tell application "Terminal" to set current settings of tabs of windows to settings set "{name}"'
    try:
        result = run(["osascript", "-e", script])
    except OSError:
        return
    if result.returncode != 0:
        detail = (result.stderr or "Could not switch open Terminal windows.").strip()
        print(detail, file=sys.stderr)


def apply_terminal_app(home: Path, theme: Theme, image_path: Path, run=None) -> bool:
    run = run_command if run is None else run
    if os.environ.get("TERM_PROGRAM") != "Apple_Terminal":
        return False
    if not image_path.is_file():
        raise RuntimeError(f"Terminal wallpaper is missing: {image_path}")
    current = _export(run)
    backup = home / ".themes" / BACKUP_PLIST
    if not backup.is_file():
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(plistlib.dumps(current, fmt=plistlib.FMT_XML))
        saved = {
            "Default Window Settings": current.get("Default Window Settings"),
            "Startup Window Settings": current.get("Startup Window Settings"),
        }
        (home / ".themes" / BACKUP_JSON).write_text(json.dumps(saved, indent=2) + "\n")
    updated = install_profile(current, theme, image_path)
    _import(updated, run)
    written = _export(run)
    verify_profile(written, theme, image_path)
    _switch_open_windows(profile_name(theme.name), run)
    return True


def restore_terminal_app(home: Path, run=None) -> str:
    """Put the saved Terminal preferences back. Returns the restored default profile name."""
    run = run_command if run is None else run
    backup = home / ".themes" / BACKUP_PLIST
    if not backup.is_file():
        raise RuntimeError("No saved Terminal.app defaults to restore.")
    saved = plistlib.loads(backup.read_bytes())
    _import(saved, run)
    written = _export(run)
    expected = saved.get("Default Window Settings")
    if written.get("Default Window Settings") != expected or written.get("Startup Window Settings") != saved.get(
        "Startup Window Settings"
    ):
        raise RuntimeError("Terminal.app defaults were not restored.")
    return str(expected) if expected else "the saved profile"
