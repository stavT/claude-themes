import json
import shutil
import stat
import sys
from pathlib import Path

from themes_cli.assets import SHADER_FOR, install_shader, install_wallpaper
from themes_cli.claude_theme import claude_document
from themes_cli.files import (
    ConfigError,
    apply_status_line,
    atomic_write,
    backup_once,
    read_json_object,
    snapshot_config,
)
from themes_cli.terminal_app import restore_terminal_app
from themes_cli.terminal_theme import ghostty_body, iterm_profile
from themes_cli.theme import failing_contrast, load_pack

COMMAND_MARKER = "themes-cli-command"
THEME_COMMAND = """---
description: List themes or switch the active one
argument-hint: "[id|full|compact|minimal|restore]"
allowed-tools: Bash(python3 *)
---

<!-- themes-cli-command -->

The user wants the active theme changed. Arguments: $ARGUMENTS

Run exactly one command and show its output. Do not call a `themes` binary.

- No arguments: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py"`
- `full`, `compact`, or `minimal`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py"` with that word
- `restore`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py" restore`
- Any other argument: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py"` with that theme id

The script installs the theme files if they are missing. Show the restart line it prints. Leave persona off unless the user asks for it. Do not add any marketplace other than stavT/claude-themes.
"""


def _set_command_text() -> str:
    here = Path(__file__).resolve()
    candidates = (
        here.parents[2] / "plugins" / "themes" / "commands" / "set.md",
        here.parents[2] / "commands" / "set.md",
    )
    for path in candidates:
        if path.is_file():
            return path.read_text()
    return THEME_COMMAND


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
    snapshot_config(claude_settings)
    snapshot_config(home / ".config" / "ghostty" / "config")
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
        install_shader(home, theme.id)
        install_wallpaper(home, theme.id)
    source = Path(__file__).resolve().parent / "statusline.py"
    status_path = home / ".themes" / "statusline"
    shutil.copy2(source, status_path)
    status_path.chmod(status_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    command = str(status_path)
    _write_status(claude_settings, claude_doc, {"type": "command", "command": command, "refreshInterval": 1})
    command_path = home / ".claude" / "commands" / "theme-set.md"
    atomic_write(command_path, _set_command_text())
    _write_status(
        cursor_settings,
        cursor_doc,
        {"type": "command", "command": command, "updateIntervalMs": 2000, "timeoutMs": 2000},
    )
    del probe
    return 0


def _write_status(path: Path, doc, block: dict) -> None:
    updated, action = apply_status_line(doc, block)
    if action == "foreign":
        print(json.dumps(block, indent=2))
        return
    if path.exists():
        backup_once(path)
    atomic_write(path, json.dumps(updated, indent=2) + "\n")


def uninstall(home: Path) -> int:
    try:
        restore_terminal_app(home)
    except (RuntimeError, OSError) as exc:
        if "No saved" not in str(exc):
            print(str(exc), file=sys.stderr)
    restored = []
    for path in (
        home / ".claude" / "settings.json",
        home / ".cursor" / "cli-config.json",
        home / ".ambiance" / "config.json",
    ):
        backup = Path(str(path) + ".themes-bak")
        if backup.is_file():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(backup.read_text())
            restored.append(str(path))
        if path.is_file():
            _strip_owned_keys(path)
            try:
                if json.loads(path.read_text()) == {}:
                    path.unlink()
            except json.JSONDecodeError:
                pass
    ghostty = home / ".config" / "ghostty" / "config"
    ghostty_bak = Path(str(ghostty) + ".themes-bak")
    if ghostty_bak.is_file():
        ghostty.write_text(ghostty_bak.read_text())
        restored.append(str(ghostty))
    elif ghostty.is_file():
        _strip_ghostty(ghostty)
    for command_name in ("theme.md", "theme-set.md"):
        command = home / ".claude" / "commands" / command_name
        if command.is_file() and COMMAND_MARKER in command.read_text():
            command.unlink()
    persona = home / ".claude" / "output-styles" / "theme-persona.md"
    if persona.is_file():
        persona.unlink()
    for theme_id in SHADER_FOR:
        for path in (
            home / ".claude" / "themes" / f"{theme_id}.json",
            home / ".ambiance" / "themes" / theme_id,
            home / ".config" / "ghostty" / "themes" / theme_id,
        ):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                shutil.rmtree(path)
    themes_dir = home / ".themes"
    if themes_dir.is_dir():
        shutil.rmtree(themes_dir)
    if restored:
        print("restored " + ", ".join(restored))
    print("uninstalled themes files from " + str(home))
    return 0


def _strip_ghostty(path: Path) -> None:
    kept = []
    for line in path.read_text().splitlines():
        key, _, value = line.partition("=")
        name = key.strip()
        if name in {"custom-shader", "background-image", "background-image-opacity", "background-image-fit"}:
            continue
        if name == "theme" and value.strip() in SHADER_FOR:
            continue
        kept.append(line)
    path.write_text(("\n".join(kept) + "\n") if kept else "")


def _strip_owned_keys(path: Path) -> None:
    try:
        doc = json.loads(path.read_text())
    except json.JSONDecodeError:
        return
    if not isinstance(doc, dict):
        return
    status = doc.get("statusLine")
    if isinstance(status, dict) and ".themes/statusline" in str(status.get("command", "")):
        doc.pop("statusLine", None)
    theme = doc.get("theme")
    if isinstance(theme, str) and theme.startswith("custom:"):
        doc.pop("theme", None)
    if doc.get("outputStyle") == "theme-persona":
        doc.pop("outputStyle", None)
    atomic_write(path, json.dumps(doc, indent=2) + "\n")


