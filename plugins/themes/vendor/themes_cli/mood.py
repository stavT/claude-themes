"""Mood file written by Claude Code Bash hooks."""

import json
import os
import re
import time
from pathlib import Path

CHECK = re.compile(
    r"(pytest|npm (run )?(test|build)|pnpm (run )?(test|build)|yarn (test|build)|bun (test|run build)|"
    r"cargo (test|build)|go test|make( (test|build))?|ctest|uv run pytest)",
    re.IGNORECASE,
)


def is_check_command(command: str) -> bool:
    return bool(CHECK.search(command))


def command_from_payload(payload: dict) -> str:
    tool_input = payload.get("tool_input") or payload.get("toolInput") or {}
    if isinstance(tool_input, dict):
        command = tool_input.get("command") or tool_input.get("cmd") or ""
        if isinstance(command, str):
            return command
    command = payload.get("command")
    return command if isinstance(command, str) else ""


def data_dir(home: Path | None = None) -> Path:
    if home is not None:
        return home / ".themes"
    if os.environ.get("THEMES_HOME"):
        return Path(os.environ["THEMES_HOME"]) / ".themes"
    state = os.environ.get("THEMES_STATE")
    if state:
        path = Path(state)
        if path.parent.name == ".themes":
            return path.parent
    return Path.home() / ".themes"


def phrase_for(home: Path, mood: str) -> tuple[str, str | None]:
    active_path = data_dir(home) / "active.json"
    fallback = "the run is clear" if mood == "proud" else "the check failed"
    color = None
    if not active_path.is_file():
        return fallback, color
    try:
        active = json.loads(active_path.read_text())
    except json.JSONDecodeError:
        return fallback, color
    theme_id = active.get("id")
    installed = home / ".ambiance" / "themes" / str(theme_id) / "theme.json"
    if theme_id and installed.is_file():
        try:
            theme = json.loads(installed.read_text())
        except json.JSONDecodeError:
            theme = {}
        moods = theme.get("moods") or {}
        key = "success" if mood == "proud" else "error"
        quotes = (moods.get(key) or {}).get("quotes") or []
        if quotes:
            fallback = quotes[0]
        terminal = theme.get("terminal") or {}
        color = terminal.get("green" if mood == "proud" else "red")
    if color is None:
        color = active.get("secondary")
    return fallback, color


def write_mood(home: Path, mood: str, phrase: str, color: str | None) -> None:
    doc = {
        "mood": mood,
        "phrase": phrase,
        "color": color,
        "at": int(time.time() * 1000),
    }
    path = data_dir(home) / "mood.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n")


def apply_mood(mood: str, payload: dict, home: Path) -> bool:
    if mood not in {"proud", "angry"}:
        return False
    command = command_from_payload(payload)
    if not command or not is_check_command(command):
        return False
    phrase, color = phrase_for(home, mood)
    write_mood(home, mood, phrase, color)
    return True


def main(argv: list[str] | None = None) -> int:
    import sys

    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] not in {"proud", "angry", "clear"}:
        print("usage: themes mood proud|angry|clear", file=sys.stderr)
        return 1
    home = Path(os.environ["THEMES_HOME"]) if os.environ.get("THEMES_HOME") else Path.home()
    if args[0] == "clear":
        path = data_dir(home) / "mood.json"
        if path.exists():
            path.unlink()
        return 0
    raw = sys.stdin.read()
    payload = {}
    if raw.strip():
        try:
            loaded = json.loads(raw)
        except json.JSONDecodeError:
            loaded = None
        if isinstance(loaded, dict):
            payload = loaded
    if not payload:
        payload = {"tool_input": {"command": "pytest"}}
    apply_mood(args[0], payload, home)
    return 0
