import json
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from themes_cli.claude_theme import claude_document
from themes_cli.files import ConfigError, apply_status_line, atomic_write, backup_once, read_json_object
from themes_cli.terminal_theme import ghostty_body, iterm_profile
from themes_cli.theme import failing_contrast, load_pack

PLUGIN_LINE = "claude plugin install ambiance --marketplace sytem643/claude-code-themes"


def install(home: Path, pack: Path, probe=None) -> int:
    themes = load_pack(pack)
    failures = []
    for theme in themes:
        for name, color, background, ratio in failing_contrast(theme):
            failures.append((theme.id, name, color, background, ratio))
    if failures:
        for theme_id, name, color, background, ratio in failures:
            print(f"{theme_id} {name} {color} on {background} contrast {ratio:.2f}", file=sys.stderr)
        return 1
    claude_settings = home / ".claude" / "settings.json"
    cursor_settings = home / ".cursor" / "cli-config.json"
    try:
        claude_doc = read_json_object(claude_settings)
        cursor_doc = read_json_object(cursor_settings)
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    for theme in themes:
        destination = home / ".ambiance" / "themes" / theme.id
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pack / theme.id / "theme.json", destination / "theme.json")
        assets = pack / theme.id / "assets"
        if assets.is_dir():
            target = destination / "assets"
            target.mkdir(parents=True, exist_ok=True)
            for asset in assets.iterdir():
                if asset.is_file():
                    shutil.copy2(asset, target / asset.name)
        atomic_write(home / ".claude" / "themes" / f"{theme.id}.json", json.dumps(claude_document(theme), indent=2) + "\n")
        atomic_write(home / ".themes" / "terminals" / "ghostty" / theme.id, ghostty_body(theme))
        atomic_write(home / ".themes" / "terminals" / "iterm" / f"{theme.id}.json", json.dumps(iterm_profile(theme), indent=2) + "\n")
    source = Path(__file__).resolve().parent / "statusline.py"
    status_path = home / ".themes" / "statusline"
    shutil.copy2(source, status_path)
    status_path.chmod(status_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    command = str(status_path)
    _write_status(claude_settings, claude_doc, {"type": "command", "command": command})
    _write_status(
        cursor_settings,
        cursor_doc,
        {"type": "command", "command": command, "updateIntervalMs": 2000, "timeoutMs": 2000},
    )
    stdout = probe() if probe is not None else _default_probe()
    if stdout is None or "ambiance" not in stdout:
        print(PLUGIN_LINE)
    return 0


def _write_status(path: Path, doc, block: dict) -> None:
    updated, action = apply_status_line(doc, block)
    if action == "foreign":
        print(json.dumps(block, indent=2))
        return
    if path.exists():
        backup_once(path)
    atomic_write(path, json.dumps(updated, indent=2) + "\n")


def _default_probe():
    if shutil.which("claude") is None:
        return None
    try:
        proc = subprocess.run(["claude", "plugin", "list"], capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout
