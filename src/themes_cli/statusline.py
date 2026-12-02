#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import unicodedata
from pathlib import Path

SEPARATOR = "  ·  "


def visible_width(text: str) -> int:
    width = 0
    for char in text:
        code = ord(char)
        if unicodedata.combining(char) or 0xFE00 <= code <= 0xFE0F:
            continue
        if unicodedata.east_asian_width(char) in {"W", "F"} or code >= 0x1F300 or code == 0x2728:
            width += 2
        else:
            width += 1
    return width


def _paint(text: str, hex_color: str) -> str:
    raw = hex_color.lstrip("#")
    red, green, blue = (int(raw[i : i + 2], 16) for i in (0, 2, 4))
    return f"\033[38;2;{red};{green};{blue}m{text}\033[0m"


def render_line(active, directory, branch, percent, columns):
    parts = [
        ("mark", f"{active['emoji']} {active['name']}", active["accent"]),
        ("phrase", active["idle"], active["secondary"]),
    ]
    if directory and Path(directory).name:
        parts.append(("folder", Path(directory).name, active["foreground"]))
    if branch:
        parts.append(("branch", branch, active["foreground"]))
    if percent is not None:
        parts.append(("percent", f"{percent}%", active["foreground"]))

    def plain() -> str:
        return SEPARATOR.join(part[1] for part in parts)

    if columns is not None:
        limit = columns - 4
        droppable = {"folder", "branch", "percent"}
        while visible_width(plain()) > limit:
            index = next((i for i in range(len(parts) - 1, -1, -1) if parts[i][0] in droppable), None)
            if index is None:
                break
            del parts[index]
    chunks = []
    for index, (_kind, text, color) in enumerate(parts):
        if index:
            chunks.append(_paint(SEPARATOR, active["muted"]))
        chunks.append(_paint(text, color))
    return "".join(chunks)


def session_bits(payload: dict):
    workspace = payload.get("workspace") or {}
    directory = workspace.get("current_dir") or payload.get("cwd")
    used = (payload.get("context_window") or {}).get("used_percentage")
    percent = None if used is None else int(round(float(used)))
    return directory, percent


def git_branch(directory: str):
    try:
        proc = subprocess.run(
            ["git", "-C", directory, "branch", "--show-current"],
            capture_output=True,
            text=True,
            timeout=0.5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    name = proc.stdout.strip()
    return name or None


def main() -> int:
    state = Path(os.environ.get("THEMES_STATE", Path.home() / ".themes" / "active.json"))
    if not state.is_file():
        return 0
    active = json.loads(state.read_text())
    raw = sys.stdin.read()
    directory = branch = percent = None
    if raw.strip():
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            directory, percent = session_bits(payload)
            if directory:
                branch = git_branch(directory)
    sys.stdout.write(render_line(active, directory, branch, percent, _columns()) + "\n")
    return 0


def _columns():
    raw = os.environ.get("COLUMNS", "")
    return int(raw) if raw.isdigit() else None


if __name__ == "__main__":
    raise SystemExit(main())
