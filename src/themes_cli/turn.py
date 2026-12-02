"""End-of-turn line for a Claude Code Stop hook. Does not continue the turn."""

import json
import os
import sys
from pathlib import Path

from themes_cli.mood import data_dir


def turn_line(active: dict) -> str:
    lines = active.get("durationLines") or ["Held for {d}"]
    template = lines[0] if lines else "Held for {d}"
    text = template.replace("{d}", "this turn")
    emoji = active.get("emoji", "")
    name = active.get("name", "")
    return f"{emoji} {name} · {text}".strip()


def message_for(payload: dict, home: Path) -> str | None:
    if payload.get("stop_hook_active") is True:
        return None
    active_path = data_dir(home) / "active.json"
    if not active_path.is_file():
        return None
    try:
        active = json.loads(active_path.read_text())
    except json.JSONDecodeError:
        return None
    theme_id = active.get("id")
    installed = home / ".ambiance" / "themes" / str(theme_id) / "theme.json"
    if theme_id and installed.is_file():
        try:
            theme = json.loads(installed.read_text())
        except json.JSONDecodeError:
            theme = {}
        if theme.get("durationLines"):
            active["durationLines"] = theme["durationLines"]
        if theme.get("emoji"):
            active["emoji"] = theme["emoji"]
        if theme.get("name"):
            active["name"] = theme["name"]
    return turn_line(active)


def main() -> int:
    home = Path(os.environ["THEMES_HOME"]) if os.environ.get("THEMES_HOME") else Path.home()
    raw = sys.stdin.read()
    payload = {}
    if raw.strip():
        try:
            loaded = json.loads(raw)
        except json.JSONDecodeError:
            loaded = None
        if isinstance(loaded, dict):
            payload = loaded
    text = message_for(payload, home)
    if text:
        json.dump({"systemMessage": text}, sys.stdout)
        sys.stdout.write("\n")
    return 0
